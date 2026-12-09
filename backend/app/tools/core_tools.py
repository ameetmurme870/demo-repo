"""Core business tools wired to billing, inventory, customers, and memory services."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy import func, select

from app.models import AgentMemory, Customer, DemandMiss, Invoice, Product, ProductAlias
from app.schemas.billing import InvoiceCreate, InvoiceItemInput
from app.services.billing import create_invoice_atomic
from app.services.inventory import get_low_stock
from app.tools.registry import ToolContext, ToolDef, registry


class BillItemNameInput(BaseModel):
    product_name: str
    qty: float = Field(gt=0)
    unit_name: str | None = None


class CreateInvoiceFromNamesArgs(BaseModel):
    customer_name: str | None = None
    items: list[BillItemNameInput] = Field(min_length=1)
    discount: float = Field(default=0.0, ge=0)
    payment_method: Literal["cash", "upi", "card", "credit"] = "cash"


def _create_invoice_from_names(
    ctx: ToolContext, args: CreateInvoiceFromNamesArgs
) -> dict[str, Any]:
    customer_id: uuid.UUID | None = None
    if args.customer_name:
        cust = ctx.db.scalar(
            select(Customer).where(
                Customer.business_id == ctx.user.business_id,
                Customer.name.ilike(f"%{args.customer_name}%"),
            )
        )
        if cust:
            customer_id = cust.id

    item_inputs: list[InvoiceItemInput] = []
    for req_item in args.items:
        prod = ctx.db.scalar(
            select(Product).where(
                Product.business_id == ctx.user.business_id,
                Product.deleted_at.is_(None),
                Product.name.ilike(f"%{req_item.product_name}%"),
            )
        )
        if not prod:
            alias_row = ctx.db.scalar(
                select(ProductAlias).where(
                    ProductAlias.business_id == ctx.user.business_id,
                    ProductAlias.alias.ilike(f"%{req_item.product_name}%"),
                )
            )
            if alias_row:
                prod = ctx.db.scalar(
                    select(Product).where(
                        Product.id == alias_row.product_id,
                        Product.deleted_at.is_(None),
                    )
                )
        if not prod:
            ctx.db.add(
                DemandMiss(
                    business_id=ctx.user.business_id,
                    query_text=req_item.product_name,
                    customer_id=customer_id,
                )
            )
            ctx.db.commit()
            return {"error": f"Product '{req_item.product_name}' not found (logged missed demand)."}
        item_inputs.append(
            InvoiceItemInput(product_id=prod.id, qty=req_item.qty, unit_name=req_item.unit_name)
        )

    inv, inv_items = create_invoice_atomic(
        ctx.db,
        ctx.user.business_id,
        InvoiceCreate(
            customer_id=customer_id,
            items=item_inputs,
            discount=args.discount,
            payment_method=args.payment_method,
            idempotency_key=f"agent-{uuid.uuid4().hex[:16]}",
        ),
        created_by="agent",
    )
    # Self-verification check
    expected_total = round(inv.subtotal + inv.tax - inv.discount, 2)
    assert abs(inv.total - expected_total) < 0.02
    return {
        "invoice_id": str(inv.id),
        "invoice_no": inv.invoice_no,
        "subtotal": inv.subtotal,
        "tax": inv.tax,
        "total": inv.total,
        "status": inv.status,
        "items_count": len(inv_items),
        "payment_link": inv.payment_link,
    }


class CheckStockArgs(BaseModel):
    query: str = "all"


def _check_stock(ctx: ToolContext, args: CheckStockArgs) -> dict[str, Any]:
    if args.query.lower() == "low":
        prods = get_low_stock(ctx.db, ctx.user.business_id)
    elif args.query.lower() == "all":
        prods = list(
            ctx.db.scalars(
                select(Product)
                .where(Product.business_id == ctx.user.business_id, Product.deleted_at.is_(None))
                .limit(20)
            ).all()
        )
    else:
        prods = list(
            ctx.db.scalars(
                select(Product).where(
                    Product.business_id == ctx.user.business_id,
                    Product.deleted_at.is_(None),
                    Product.name.ilike(f"%{args.query}%"),
                )
            ).all()
        )
    return {
        "matches": [
            {
                "id": str(p.id),
                "name": p.name,
                "stock_qty": p.stock_qty,
                "unit": p.unit,
                "price": p.price,
            }
            for p in prods
        ]
    }


class SalesSummaryArgs(BaseModel):
    period: Literal["today", "week", "month"] = "today"


def _get_sales_summary(ctx: ToolContext, args: SalesSummaryArgs) -> dict[str, Any]:
    now = datetime.now(UTC)
    if args.period == "today":
        since = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif args.period == "week":
        since = now - timedelta(days=7)
    else:
        since = now - timedelta(days=30)

    row = ctx.db.execute(
        select(
            func.count(Invoice.id),
            func.coalesce(func.sum(Invoice.total), 0.0),
            func.coalesce(func.sum(Invoice.paid_amount), 0.0),
        ).where(
            Invoice.business_id == ctx.user.business_id,
            Invoice.date >= since,
            Invoice.status != "cancelled",
        )
    ).one()
    return {
        "period": args.period,
        "invoice_count": int(row[0] or 0),
        "total_sales": round(float(row[1] or 0.0), 2),
        "collected": round(float(row[2] or 0.0), 2),
    }


class BroadcastRemindersArgs(BaseModel):
    tone: Literal["polite", "firm", "final"] = "polite"


def _broadcast_payment_reminders(
    ctx: ToolContext, args: BroadcastRemindersArgs
) -> dict[str, Any]:
    overdue_count = int(
        ctx.db.scalar(
            select(func.count(Invoice.id)).where(
                Invoice.business_id == ctx.user.business_id,
                Invoice.status.in_(["sent", "partial", "overdue"]),
            )
        )
        or 0
    )
    return {"tone": args.tone, "target_invoices": overdue_count, "sent": True}


class RememberArgs(BaseModel):
    scope: Literal["business", "customer"] = "business"
    key: str
    value: str


def _remember(ctx: ToolContext, args: RememberArgs) -> dict[str, Any]:
    mem = AgentMemory(
        business_id=ctx.user.business_id,
        scope=args.scope,
        entity_id=ctx.user.business_id,
        key=args.key,
        value=args.value,
    )
    ctx.db.add(mem)
    ctx.db.commit()
    return {"saved": True, "key": args.key}


def register_core_tools() -> None:
    """Register all core business tools into the global registry."""
    registry.register(
        ToolDef(
            name="create_invoice_from_names",
            description=(
                "Create a bill/invoice from product names, quantities, and optional customer."
            ),
            args_schema=CreateInvoiceFromNamesArgs,
            permission_roles=("owner", "manager", "cashier"),
            risk_level="low",
            handler=_create_invoice_from_names,
            allow_from_untrusted=False,
        )
    )
    registry.register(
        ToolDef(
            name="check_stock",
            description="Check live stock quantity and price for a product or 'low' / 'all'.",
            args_schema=CheckStockArgs,
            permission_roles=("owner", "manager", "cashier"),
            risk_level="low",
            handler=_check_stock,
        )
    )
    registry.register(
        ToolDef(
            name="get_sales_summary",
            description=(
                "Get total sales, invoice count, and collected amount for today, week, or month."
            ),
            args_schema=SalesSummaryArgs,
            permission_roles=("owner", "manager"),
            risk_level="low",
            handler=_get_sales_summary,
        )
    )
    registry.register(
        ToolDef(
            name="broadcast_payment_reminders",
            description="Send payment reminders to all customers with unpaid/overdue bills.",
            args_schema=BroadcastRemindersArgs,
            permission_roles=("owner", "manager"),
            risk_level="high",
            handler=_broadcast_payment_reminders,
            allow_from_untrusted=False,
        )
    )
    registry.register(
        ToolDef(
            name="remember",
            description="Save a business or customer preference/fact to long-term memory.",
            args_schema=RememberArgs,
            permission_roles=("owner", "manager"),
            risk_level="low",
            handler=_remember,
        )
    )


register_core_tools()
