"""Customer communication, consent/quiet-hours, live-data bot, supplier loop, and loyalty."""

import hashlib
import hmac
import re
import uuid
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError, NotFoundError, UnauthorizedError
from app.guardrails.injection import detect_prompt_injection
from app.integrations.messaging import resolve_messaging_adapter
from app.models import (
    AgentAction,
    Business,
    Customer,
    KnowledgeChunk,
    LoyaltyCard,
    LoyaltyStamp,
    Message,
    Product,
    PromiseToPay,
    PurchaseOrder,
    SupplierThread,
)


def _in_quiet_hours(now_t: time, start_str: str, end_str: str) -> bool:
    sh, sm = (int(x) for x in start_str.split(":"))
    eh, em = (int(x) for x in end_str.split(":"))
    start_t, end_t = time(sh, sm), time(eh, em)
    if start_t <= end_t:
        return start_t <= now_t <= end_t
    return now_t >= start_t or now_t <= end_t


def send_customer_message(
    db: Session,
    *,
    business_id: uuid.UUID,
    customer_id: uuid.UUID,
    channel: str,
    content: str,
    now_override: time | None = None,
) -> Message:
    """Send an outbound customer message after enforcing consent and quiet hours."""
    biz = db.scalar(select(Business).where(Business.id == business_id))
    cust = db.scalar(
        select(Customer).where(Customer.id == customer_id, Customer.business_id == business_id)
    )
    if not biz or not cust:
        raise NotFoundError("Business or customer not found.")

    if channel == "whatsapp" and not cust.consent_whatsapp:
        raise AppError("NO_CONSENT", f"{cust.name} has not opted in for WhatsApp messages.")

    now_t = now_override or datetime.now(UTC).time()
    if _in_quiet_hours(now_t, biz.quiet_start, biz.quiet_end):
        raise AppError(
            "QUIET_HOURS",
            f"Quiet hours active ({biz.quiet_start}–{biz.quiet_end}). Message not sent.",
        )

    adapter = resolve_messaging_adapter(db, business_id, channel)
    result = adapter.send_text(cust.phone, content)

    msg = Message(
        business_id=business_id,
        customer_id=cust.id,
        channel=channel,
        direction="out",
        content=content,
        status=result["status"],
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def answer_customer_query(
    db: Session,
    *,
    business_id: uuid.UUID,
    customer_id: uuid.UUID | None,
    question: str,
) -> dict[str, Any]:
    """Answer a customer question using live stock/price and business FAQs only."""
    if detect_prompt_injection(question):
        return {
            "reply": "I can only help with product prices, availability, and order status. "
            "The shop owner will reply soon.",
            "escalated": True,
            "blocked_injection": True,
        }

    # Check live product availability/price
    words = [w.strip("?.,!") for w in question.split() if len(w.strip("?.,!")) >= 3]
    matched_products: list[Product] = []
    for w in words:
        found = list(
            db.scalars(
                select(Product)
                .where(
                    Product.business_id == business_id,
                    Product.deleted_at.is_(None),
                    Product.is_active.is_(True),
                    Product.name.ilike(f"%{w}%"),
                )
                .limit(3)
            ).all()
        )
        matched_products.extend(found)
        if matched_products:
            break

    if matched_products:
        p = matched_products[0]
        avail = "in stock" if p.stock_qty > 0 else "currently out of stock"
        reply = f"{p.name} is {avail} at Rs {p.price:.2f} per {p.unit}."
        return {"reply": reply, "escalated": False, "customer_id": str(customer_id or "")}

    # Fallback to business-scoped knowledge_chunks
    for w in words:
        chunk = db.scalar(
            select(KnowledgeChunk).where(
                KnowledgeChunk.business_id == business_id,
                KnowledgeChunk.content.ilike(f"%{w}%"),
            )
        )
        if chunk:
            return {"reply": chunk.content, "escalated": False}

    return {
        "reply": "Let me check with the shop owner and get back to you shortly.",
        "escalated": True,
    }


def parse_supplier_reply(
    db: Session,
    *,
    business_id: uuid.UUID,
    po_id: uuid.UUID,
    reply_text: str,
) -> dict[str, Any]:
    """Parse untrusted supplier quote reply and queue owner approval (9D-8)."""
    po = db.scalar(
        select(PurchaseOrder).where(
            PurchaseOrder.id == po_id, PurchaseOrder.business_id == business_id
        )
    )
    if not po:
        raise NotFoundError("Purchase order not found.")

    price_match = re.search(r"(?:rs\.?|inr|₹)?\s*(\d+(?:\.\d{1,2})?)", reply_text, re.IGNORECASE)
    quoted_price = float(price_match.group(1)) if price_match else None

    thread = db.scalar(
        select(SupplierThread).where(
            SupplierThread.po_id == po.id, SupplierThread.business_id == business_id
        )
    )
    if not thread:
        thread = SupplierThread(
            business_id=business_id,
            po_id=po.id,
            supplier_id=po.supplier_id,
            messages_json=[],
        )
        db.add(thread)

    msgs = list(thread.messages_json or [])
    msgs.append({"direction": "in", "text": reply_text, "ts": datetime.now(UTC).isoformat()})
    thread.messages_json = msgs
    thread.parsed_quote_json = {"quoted_price": quoted_price, "raw_excerpt": reply_text[:200]}
    thread.status = "quoted"

    # Always require owner approval before confirming PO
    action = AgentAction(
        business_id=business_id,
        agent_name="comms",
        tool_name="approve_supplier_quote",
        input_json={"po_id": str(po.id), "quoted_price": quoted_price},
        status="pending_approval",
        confidence=0.85,
        reasoning=f"Supplier quoted Rs {quoted_price}" if quoted_price else "Supplier replied",
        expected_impact="Updates draft PO and sends confirmation.",
        expires_at=datetime.now(UTC) + timedelta(hours=24),
    )
    db.add(action)
    db.commit()
    return {
        "po_id": str(po.id),
        "quoted_price": quoted_price,
        "approval_action_id": str(action.id),
        "status": "pending_approval",
    }


def record_promise(
    db: Session,
    *,
    business_id: uuid.UUID,
    customer_id: uuid.UUID,
    invoice_id: uuid.UUID,
    promised_date: date,
) -> PromiseToPay:
    """Record a customer's promise-to-pay date (9D-11)."""
    promise = PromiseToPay(
        business_id=business_id,
        customer_id=customer_id,
        invoice_id=invoice_id,
        promised_date=promised_date,
    )
    db.add(promise)
    db.commit()
    db.refresh(promise)
    return promise


def add_loyalty_stamp(
    db: Session,
    *,
    business_id: uuid.UUID,
    customer_id: uuid.UUID,
    card_name: str = "Regular Shopper",
    stamps_required: int = 10,
    reward: str = "Free gift on 10th stamp",
) -> dict[str, Any]:
    """Increment a customer's visual loyalty stamp card (9D-16)."""
    card = db.scalar(
        select(LoyaltyCard).where(
            LoyaltyCard.business_id == business_id, LoyaltyCard.name == card_name
        )
    )
    if not card:
        card = LoyaltyCard(
            business_id=business_id,
            name=card_name,
            stamps_required=stamps_required,
            reward=reward,
        )
        db.add(card)
        db.flush()

    stamp = db.scalar(
        select(LoyaltyStamp).where(
            LoyaltyStamp.business_id == business_id,
            LoyaltyStamp.customer_id == customer_id,
            LoyaltyStamp.card_id == card.id,
        )
    )
    if not stamp:
        stamp = LoyaltyStamp(
            business_id=business_id, customer_id=customer_id, card_id=card.id, count=1
        )
        db.add(stamp)
    else:
        stamp.count += 1

    db.commit()
    return {
        "card": card.name,
        "count": stamp.count,
        "stamps_required": card.stamps_required,
        "reward_unlocked": stamp.count >= card.stamps_required,
    }


def verify_hmac_signature(raw_body: bytes, signature_header: str | None, secret: str) -> None:
    """Verify HMAC-SHA256 webhook signature (Meta / Razorpay) and reject forged requests."""
    if not secret:
        raise UnauthorizedError("Webhook secret not configured.")
    if not signature_header:
        raise UnauthorizedError("Missing webhook signature.")
    provided = signature_header.removeprefix("sha256=").strip()
    expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, provided):
        raise UnauthorizedError("Invalid webhook signature.")
