"""Analytics, safe text-to-SQL, money-leak detector, health score, GST CSV, and loan PDF."""

import csv
import hashlib
import io
import re
import secrets
import uuid
from datetime import UTC, date, datetime, timedelta
from typing import Any

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.core.cache import hot_cache
from app.core.errors import AppError, ForbiddenError, NotFoundError, UnauthorizedError
from app.guardrails.approvals import write_audit
from app.models import (
    AccountantLink,
    Business,
    Customer,
    Expense,
    HealthScore,
    Invoice,
    InvoiceItem,
    LeakFinding,
    Product,
    StockMovement,
)
from app.services.inventory import get_expiring_soon, get_low_stock

_FORBIDDEN_SQL = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|replace|attach|pragma|grant|revoke)\b",
    re.IGNORECASE,
)
_ALLOWED_TABLES = {"invoices", "invoice_items", "products", "customers", "expenses", "payments"}


def get_dashboard_summary(db: Session, business_id: uuid.UUID) -> dict[str, Any]:
    """Return key metrics for the Home dashboard (cached 15s)."""
    cache_key = f"dash:{business_id}"
    cached = hot_cache.get(cache_key)
    if isinstance(cached, dict):
        return cached

    today_start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    today_sales = float(
        db.scalar(
            select(func.coalesce(func.sum(Invoice.total), 0.0)).where(
                Invoice.business_id == business_id,
                Invoice.date >= today_start,
                Invoice.status != "cancelled",
            )
        )
        or 0.0
    )
    dues = float(
        db.scalar(
            select(func.coalesce(func.sum(Invoice.total - Invoice.paid_amount), 0.0)).where(
                Invoice.business_id == business_id,
                Invoice.status.in_(["sent", "partial", "overdue"]),
            )
        )
        or 0.0
    )
    low_count = len(get_low_stock(db, business_id))
    exp_count = len(get_expiring_soon(db, business_id, 14))
    result = {
        "today_sales": round(today_sales, 2),
        "money_to_collect": round(dues, 2),
        "low_stock_count": low_count,
        "expiring_soon_count": exp_count,
    }
    hot_cache.set(cache_key, result)
    return result


def get_pnl_report(db: Session, business_id: uuid.UUID, days: int = 30) -> dict[str, Any]:
    """Compute sales, COGS, expenses, and net profit for the given window."""
    since = datetime.now(UTC) - timedelta(days=days)
    inv_rows = db.execute(
        select(
            func.count(Invoice.id),
            func.coalesce(func.sum(Invoice.total), 0.0),
            func.coalesce(func.sum(Invoice.tax), 0.0),
        ).where(
            Invoice.business_id == business_id,
            Invoice.date >= since,
            Invoice.status != "cancelled",
        )
    ).one()

    cogs = float(
        db.scalar(
            select(func.coalesce(func.sum(InvoiceItem.qty * Product.cost_price), 0.0))
            .join(Product, Product.id == InvoiceItem.product_id)
            .join(Invoice, Invoice.id == InvoiceItem.invoice_id)
            .where(
                Invoice.business_id == business_id,
                Invoice.date >= since,
                Invoice.status != "cancelled",
            )
        )
        or 0.0
    )
    expenses = float(
        db.scalar(
            select(func.coalesce(func.sum(Expense.amount), 0.0)).where(
                Expense.business_id == business_id,
                Expense.date >= (date.today() - timedelta(days=days)),
            )
        )
        or 0.0
    )
    revenue = float(inv_rows[1] or 0.0)
    tax_total = float(inv_rows[2] or 0.0)
    net_profit = round(revenue - tax_total - cogs - expenses, 2)
    return {
        "period_days": days,
        "invoice_count": int(inv_rows[0] or 0),
        "revenue": round(revenue, 2),
        "gst_collected": round(tax_total, 2),
        "cogs": round(cogs, 2),
        "expenses": round(expenses, 2),
        "net_profit": net_profit,
    }


def detect_money_leaks(db: Session, business_id: uuid.UUID) -> list[dict[str, Any]]:
    """Detect below-cost sales, unusual discounts, and negative stock adjustments (9D-10)."""
    findings: list[dict[str, Any]] = []

    below_cost = db.execute(
        select(InvoiceItem, Product.name, Product.cost_price, Invoice.invoice_no)
        .join(Product, Product.id == InvoiceItem.product_id)
        .join(Invoice, Invoice.id == InvoiceItem.invoice_id)
        .where(
            Invoice.business_id == business_id,
            Invoice.status != "cancelled",
            InvoiceItem.unit_price < Product.cost_price,
        )
        .limit(20)
    ).all()
    for item, pname, cost_price, inv_no in below_cost:
        loss = round((cost_price - item.unit_price) * item.qty, 2)
        findings.append(
            {
                "type": "below_cost_sale",
                "severity": "high",
                "rupee_impact": loss,
                "detail": (
                    f"{pname} sold at Rs {item.unit_price} (< cost Rs {cost_price}) on {inv_no}"
                ),
            }
        )

    odd_discounts = db.scalars(
        select(Invoice)
        .where(
            Invoice.business_id == business_id,
            Invoice.status != "cancelled",
            Invoice.subtotal > 0,
            Invoice.discount > (Invoice.subtotal * 0.25),
        )
        .limit(20)
    ).all()
    for inv in odd_discounts:
        findings.append(
            {
                "type": "unusual_discount",
                "severity": "medium",
                "rupee_impact": round(inv.discount, 2),
                "detail": f"High discount Rs {inv.discount} on {inv.invoice_no}",
            }
        )

    neg_adj = db.execute(
        select(StockMovement, Product.name, Product.cost_price)
        .join(Product, Product.id == StockMovement.product_id)
        .where(
            StockMovement.business_id == business_id,
            StockMovement.reason == "adjustment",
            StockMovement.change_qty < 0,
        )
        .limit(20)
    ).all()
    for mov, pname, cost_price in neg_adj:
        impact = round(abs(mov.change_qty) * cost_price, 2)
        findings.append(
            {
                "type": "stock_mismatch",
                "severity": "medium",
                "rupee_impact": impact,
                "detail": f"Unexplained stock write-off of {abs(mov.change_qty)} {pname}",
            }
        )

    for f in findings:
        db.add(
            LeakFinding(
                business_id=business_id,
                type=f["type"],
                severity=f["severity"],
                detail_json=f,
            )
        )
    db.commit()
    return findings


def compute_health_score(db: Session, business_id: uuid.UUID) -> dict[str, Any]:
    """Compute 0-100 Business Health Score with top 3 actionable fixes (9D-19)."""
    summary = get_dashboard_summary(db, business_id)
    leaks = detect_money_leaks(db, business_id)

    score = 100
    fixes: list[str] = []
    if summary["money_to_collect"] > 5000:
        score -= 15
        fixes.append("Collect overdue customer dues via WhatsApp reminders.")
    if summary["low_stock_count"] > 0:
        score -= min(20, summary["low_stock_count"] * 3)
        fixes.append(f"Reorder {summary['low_stock_count']} low-stock items.")
    if summary["expiring_soon_count"] > 0:
        score -= min(15, summary["expiring_soon_count"] * 3)
        fixes.append("Run a clearance discount on expiring items.")
    if leaks:
        score -= min(20, len(leaks) * 4)
        fixes.append("Review below-cost sales and unusual discounts in Leak Detector.")

    score = max(0, min(100, score))
    breakdown = {"score": score, "fixes": fixes[:3], "leaks_found": len(leaks)}
    db.add(
        HealthScore(
            business_id=business_id,
            date=date.today(),
            score=score,
            breakdown_json=breakdown,
        )
    )
    db.commit()
    return breakdown


def safe_text_to_sql(db: Session, business_id: uuid.UUID, sql_query: str) -> list[dict[str, Any]]:
    """Execute a strictly validated, whitelisted, tenant-scoped SELECT query."""
    cleaned = sql_query.strip().rstrip(";")
    if not cleaned.lower().startswith("select "):
        raise ForbiddenError("Only SELECT queries are permitted.")
    if ";" in cleaned or "--" in cleaned or "/*" in cleaned or _FORBIDDEN_SQL.search(cleaned):
        raise ForbiddenError("Disallowed SQL syntax detected.")

    # Verify all FROM/JOIN table names are whitelisted
    tables = re.findall(r"(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)", cleaned, re.IGNORECASE)
    if not tables or any(t.lower() not in _ALLOWED_TABLES for t in tables):
        raise ForbiddenError("Query references a non-whitelisted table.")

    # Wrap in tenant-safe subquery if single table or require business_id filter
    if "business_id" not in cleaned.lower():
        raise ForbiddenError("Query must filter by business_id.")

    bid_param = (
        business_id.hex
        if (db.bind and db.bind.dialect.name == "sqlite")
        else str(business_id)
    )
    limited_sql = f"SELECT * FROM ({cleaned}) AS safe_q LIMIT 100"  # noqa: S608
    rows = db.execute(text(limited_sql), {"business_id": bid_param}).mappings().all()
    return [dict(r) for r in rows]


def generate_gst_csv(db: Session, business_id: uuid.UUID) -> str:
    """Export GSTR-1 style draft summary CSV for accountant verification."""
    rows = db.execute(
        select(Invoice.invoice_no, Invoice.date, Invoice.subtotal, Invoice.tax, Invoice.total)
        .where(Invoice.business_id == business_id, Invoice.status != "cancelled")
        .order_by(Invoice.date.desc())
    ).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Invoice No", "Date", "Taxable Value", "GST Tax", "Total", "Note"])
    for inv_no, dt, sub, tax, total in rows:
        writer.writerow([inv_no, dt.strftime("%d/%m/%Y"), sub, tax, total, "Draft for CA review"])
    return buf.getvalue()


def generate_loan_ready_pdf(db: Session, business_id: uuid.UUID) -> bytes:
    """Generate a 12-month supporting business summary PDF for lenders (9D-20)."""
    biz = db.scalar(select(Business).where(Business.id == business_id))
    if not biz:
        raise NotFoundError("Business not found.")
    pnl = get_pnl_report(db, business_id, days=365)
    cust_count = int(
        db.scalar(select(func.count(Customer.id)).where(Customer.business_id == business_id)) or 0
    )

    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, 790, f"Loan-Ready Business Summary: {biz.name}")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(40, 770, f"Business Type: {biz.type.title()} | GSTIN: {biz.gstin or 'N/A'}")
    pdf.drawString(40, 745, f"12-Month Revenue: Rs {pnl['revenue']:.2f}")
    pdf.drawString(40, 728, f"12-Month Invoices: {pnl['invoice_count']}")
    pdf.drawString(40, 711, f"Estimated Net Profit: Rs {pnl['net_profit']:.2f}")
    pdf.drawString(40, 694, f"Registered Customers: {cust_count}")
    pdf.setFont("Helvetica-Oblique", 8)
    pdf.drawString(
        40,
        660,
        "Supporting document from owner records. Lenders make their own credit decisions.",
    )
    pdf.showPage()
    pdf.save()
    return buf.getvalue()


def create_accountant_link(
    db: Session, business_id: uuid.UUID, user_id: uuid.UUID, expires_hours: int = 72
) -> dict[str, str]:
    """Create a read-only, expiring, revocable accountant link (9D-21)."""
    raw_token = secrets.token_urlsafe(24)
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    link = AccountantLink(
        business_id=business_id,
        token_hash=token_hash,
        scope="gst_sales",
        expires_at=datetime.now(UTC) + timedelta(hours=expires_hours),
    )
    db.add(link)
    write_audit(
        db,
        business_id=business_id,
        user_id=user_id,
        action="create_accountant_link",
        entity="accountant_links",
        entity_id=str(link.id),
    )
    db.commit()
    return {"id": str(link.id), "token": raw_token, "expires_at": link.expires_at.isoformat()}


def read_accountant_portal(db: Session, raw_token: str) -> dict[str, Any]:
    """Read-only GST & sales view for a valid, non-revoked, unexpired accountant link."""
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    link = db.scalar(select(AccountantLink).where(AccountantLink.token_hash == token_hash))
    if not link or link.revoked_at is not None:
        raise UnauthorizedError("Accountant link is invalid or revoked.")
    if link.expires_at.replace(tzinfo=UTC) < datetime.now(UTC):
        raise AppError("LINK_EXPIRED", "Accountant link has expired.")

    write_audit(
        db,
        business_id=link.business_id,
        user_id=None,
        action="accountant_link_accessed",
        entity="accountant_links",
        entity_id=str(link.id),
    )
    db.commit()
    return {
        "scope": link.scope,
        "pnl_30d": get_pnl_report(db, link.business_id, days=30),
        "gst_csv_preview": generate_gst_csv(db, link.business_id)[:1000],
    }
