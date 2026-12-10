"""Rich, business-type-aware mock data seeder for instant demos and judge showcases."""

import uuid
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AgentAction,
    AutonomyRule,
    Business,
    Customer,
    Expense,
    IntegrationStatus,
    Invoice,
    InvoiceItem,
    Message,
    Payment,
    POItem,
    Product,
    PurchaseOrder,
    Supplier,
)

CATALOG_BY_TYPE: dict[str, list[tuple[str, str, str, float, float, float, float, float]]] = {
    "kirana": [
        ("Basmati Rice 5kg", "Staples", "pack", 480.0, 390.0, 5.0, 24.0, 5.0),
        ("Sunflower Oil 1L", "Oils", "litre", 145.0, 120.0, 5.0, 3.0, 8.0),
        ("Toor Dal 1kg", "Pulses", "kg", 158.0, 130.0, 0.0, 18.0, 5.0),
        ("Amul Butter 500g", "Dairy", "pack", 275.0, 235.0, 12.0, 2.0, 6.0),
        ("Tata Tea Gold 250g", "Beverages", "pack", 140.0, 112.0, 5.0, 16.0, 5.0),
        ("Aashirvaad Atta 10kg", "Flour", "pack", 435.0, 365.0, 0.0, 12.0, 4.0),
    ],
    "pharmacy": [
        ("Paracetamol 650mg Strip", "Tablets", "pack", 32.0, 19.0, 12.0, 48.0, 10.0),
        ("Azithromycin 500mg", "Antibiotics", "pack", 118.0, 82.0, 12.0, 4.0, 10.0),
        ("Digital Thermometer", "Devices", "pcs", 240.0, 155.0, 18.0, 11.0, 4.0),
        ("Cough Relief Syrup 100ml", "Syrups", "pcs", 95.0, 64.0, 12.0, 3.0, 6.0),
        ("Vitamin D3 Capsules", "Supplements", "pack", 180.0, 125.0, 18.0, 22.0, 5.0),
        ("N95 Surgical Mask", "Safety", "pcs", 45.0, 22.0, 5.0, 65.0, 15.0),
    ],
    "restaurant": [
        ("Paneer Butter Masala", "Main Course", "pcs", 260.0, 110.0, 5.0, 30.0, 5.0),
        ("Masala Dosa Combo", "South Indian", "pcs", 120.0, 45.0, 5.0, 40.0, 8.0),
        ("Fresh Lime Soda", "Beverages", "pcs", 65.0, 18.0, 5.0, 4.0, 10.0),
        ("Veg Biryani Family Pack", "Rice", "pack", 420.0, 185.0, 5.0, 15.0, 4.0),
        ("Filter Coffee", "Beverages", "pcs", 45.0, 12.0, 5.0, 55.0, 10.0),
        ("Gulab Jamun (2 pcs)", "Desserts", "pack", 80.0, 30.0, 5.0, 3.0, 6.0),
    ],
    "salon": [
        ("Classic Haircut & Styling", "Haircare", "pcs", 350.0, 80.0, 18.0, 99.0, 5.0),
        ("Keratin Smooth Treatment", "Treatments", "pcs", 2400.0, 750.0, 18.0, 12.0, 3.0),
        ("Argan Hair Serum 100ml", "Retail", "pcs", 550.0, 340.0, 18.0, 3.0, 5.0),
        ("Herbal Gold Facial", "Skincare", "pcs", 1250.0, 380.0, 18.0, 18.0, 4.0),
        ("Beard Grooming & Spa", "Grooming", "pcs", 250.0, 60.0, 18.0, 99.0, 5.0),
        ("Anti-Dandruff Shampoo 250ml", "Retail", "pcs", 420.0, 260.0, 18.0, 2.0, 5.0),
    ],
    "boutique": [
        ("Chanderi Cotton Kurti", "Ethnic Wear", "pcs", 1450.0, 820.0, 5.0, 16.0, 4.0),
        ("Handloom Silk Dupatta", "Accessories", "pcs", 890.0, 520.0, 5.0, 2.0, 5.0),
        ("Tailored Linen Blazer", "Formals", "pcs", 2950.0, 1650.0, 12.0, 9.0, 3.0),
        ("Embroidered Potli Bag", "Accessories", "pcs", 650.0, 330.0, 12.0, 3.0, 5.0),
        ("Festive Anarkali Set", "Occasion", "pcs", 3600.0, 2100.0, 12.0, 7.0, 2.0),
        ("Organic Cotton Scarf", "Accessories", "pcs", 450.0, 210.0, 5.0, 21.0, 5.0),
    ],
    "electronics": [
        ("65W GaN Fast Charger", "Accessories", "pcs", 1499.0, 920.0, 18.0, 18.0, 5.0),
        ("ANC Wireless Earbuds", "Audio", "pcs", 2299.0, 1450.0, 18.0, 3.0, 5.0),
        ("Braided USB-C Cable 1.5m", "Cables", "pcs", 399.0, 180.0, 18.0, 34.0, 8.0),
        ("20000mAh Power Bank", "Power", "pcs", 1899.0, 1240.0, 18.0, 2.0, 4.0),
        ("Tempered Glass Guard", "Protection", "pcs", 249.0, 65.0, 18.0, 45.0, 10.0),
        ("Smart LED Desk Lamp", "Lighting", "pcs", 1199.0, 760.0, 18.0, 10.0, 3.0),
    ],
}


def seed_demo_business_data(
    db: Session,
    business_id: uuid.UUID,
    business_type: str,
    *,
    force: bool = False,
) -> dict[str, int]:
    """Populate realistic domain data so dashboards, billing, WhatsApp, and approvals shine."""
    existing = db.scalar(select(Product.id).where(Product.business_id == business_id))
    if existing and not force:
        return {"products": 0, "customers": 0, "invoices": 0}

    now = datetime.now(UTC)
    items = CATALOG_BY_TYPE.get(business_type, CATALOG_BY_TYPE["kirana"])
    prefix = business_type[:3].upper()

    sup1 = Supplier(
        business_id=business_id,
        name="Metro Wholesale Distributors",
        phone="+919820011223",
        email="orders@metrowholesale.in",
        lead_time_days=2,
        rating=4.7,
    )
    sup2 = Supplier(
        business_id=business_id,
        name="Bharat Supply Co.",
        phone="+919811144556",
        email="dispatch@bharatsupply.in",
        lead_time_days=3,
        rating=4.4,
    )
    db.add_all([sup1, sup2])
    db.flush()

    created_products: list[Product] = []
    for idx, (name, cat, unit, price, cost, gst, qty, reorder) in enumerate(items, start=1):
        p = Product(
            business_id=business_id,
            sku=f"{prefix}-{idx:03d}-{str(uuid.uuid4())[:4].upper()}",
            name=name,
            category=cat,
            unit=unit,
            price=price,
            cost_price=cost,
            gst_rate=gst,
            stock_qty=qty,
            reorder_point=reorder,
            reorder_qty=20.0,
            expiry_date=date.today() + timedelta(days=6) if idx == 4 else None,
            supplier_id=sup1.id if idx % 2 else sup2.id,
        )
        db.add(p)
        created_products.append(p)
    db.flush()

    cust_specs = [
        ("Ramesh Sharma", "+919845012345", 2000.0, 91.0),
        ("Priya Nair", "+919886054321", 3500.0, 95.0),
        ("Anil Verma", "+919822098765", 1000.0, 62.0),
        ("Sunita Kulkarni", "+919810077889", 2500.0, 84.0),
    ]
    customers: list[Customer] = []
    for cname, cphone, climit, trust in cust_specs:
        c = Customer(
            business_id=business_id,
            name=cname,
            phone=cphone,
            credit_limit=climit,
            trust_score=trust,
            consent_whatsapp=True,
            consent_at=now - timedelta(days=5),
            segment="loyal" if trust >= 85 else "regular",
        )
        db.add(c)
        customers.append(c)
    db.flush()

    # 3 paid invoices today + 1 pending Udhaar invoice for live Money to Collect
    inv_defs = [
        (customers[0], created_products[0], 2.0, "upi", "paid", 0),
        (customers[1], created_products[2], 3.0, "cash", "paid", 0),
        (customers[2], created_products[4], 2.0, "credit", "sent", 0),
        (customers[3], created_products[1], 4.0, "upi", "paid", 2),
    ]
    inv_count = 0
    for idx, (cust, prod, qty, method, status, days_ago) in enumerate(inv_defs, start=1):
        sub = round(prod.price * qty, 2)
        tax = round(sub * (prod.gst_rate / 100.0), 2)
        tot = round(sub + tax, 2)
        paid_amt = tot if status == "paid" else 0.0
        inv = Invoice(
            business_id=business_id,
            invoice_no=f"UDY-{now.year}-{idx:03d}-{str(uuid.uuid4())[:3].upper()}",
            customer_id=cust.id,
            date=now - timedelta(days=days_ago),
            subtotal=sub,
            tax=tax,
            total=tot,
            paid_amount=paid_amt,
            status=status,
            created_by="demo_seed",
            idempotency_key=f"seed-{business_id}-{idx}-{uuid.uuid4().hex[:6]}",
        )
        db.add(inv)
        db.flush()
        db.add(
            InvoiceItem(
                business_id=business_id,
                invoice_id=inv.id,
                product_id=prod.id,
                qty=qty,
                unit_name=prod.unit,
                unit_price=prod.price,
                gst_rate=prod.gst_rate,
                line_total=tot,
            )
        )
        if status == "paid":
            db.add(
                Payment(
                    business_id=business_id,
                    invoice_id=inv.id,
                    amount=tot,
                    method=method,
                    verification_status="verified",
                )
            )
        inv_count += 1

    # Expenses
    db.add_all(
        [
            Expense(
                business_id=business_id,
                category="rent",
                amount=12000.0,
                date=date.today() - timedelta(days=3),
                notes="Shop monthly rent",
            ),
            Expense(
                business_id=business_id,
                category="electricity",
                amount=1850.0,
                date=date.today() - timedelta(days=1),
                notes="Commercial power bill",
            ),
            Expense(
                business_id=business_id,
                category="transport",
                amount=650.0,
                date=date.today(),
                notes="Morning stock delivery",
            ),
        ]
    )

    # Draft PO for a low stock item
    low_prod = created_products[1]
    po = PurchaseOrder(
        business_id=business_id,
        supplier_id=sup1.id,
        status="draft",
        total=round(20 * low_prod.cost_price, 2),
        created_by="ai",
    )
    db.add(po)
    db.flush()
    db.add(
        POItem(
            business_id=business_id,
            po_id=po.id,
            product_id=low_prod.id,
            qty=20,
            cost=low_prod.cost_price,
        )
    )

    # Pending Approvals so Approval Inbox & Bell badge showcase HITL guardrails
    db.add_all(
        [
            AgentAction(
                business_id=business_id,
                agent_name="comms_agent",
                tool_name="broadcast_payment_reminders",
                input_json={"tone": "polite"},
                status="pending_approval",
                confidence=0.92,
                reasoning="Anil Verma has 1 overdue Udhaar invoice. Send polite WhatsApp reminder.",
                expected_impact="Improves cash collection by ~₹280",
            ),
            AgentAction(
                business_id=business_id,
                agent_name="inventory_agent",
                tool_name="check_stock",
                input_json={"query": low_prod.name},
                status="pending_approval",
                confidence=0.88,
                reasoning=(
                    f"{low_prod.name} is below reorder point "
                    f"({low_prod.stock_qty} left). Review restock."
                ),
                expected_impact="Prevents out-of-stock loss",
            ),
        ]
    )

    # Default Autonomy Rules with clear ₹1,000 limit
    db.add_all(
        [
            AutonomyRule(
                business_id=business_id,
                action_type="create_invoice_from_names",
                auto_enabled=True,
                limit_amount=1000.0,
            ),
            AutonomyRule(
                business_id=business_id,
                action_type="check_stock",
                auto_enabled=True,
                limit_amount=500.0,
            ),
        ]
    )

    # Pre-connected WhatsApp + sample outbox messages
    existing_wa = db.scalar(
        select(IntegrationStatus).where(
            IntegrationStatus.business_id == business_id,
            IntegrationStatus.name == "whatsapp",
        )
    )
    if not existing_wa:
        db.add(
            IntegrationStatus(
                business_id=business_id,
                name="whatsapp",
                status="connected",
                detail="Connected: +919876543210",
            )
        )

    db.add_all(
        [
            Message(
                business_id=business_id,
                customer_id=customers[0].id,
                channel="whatsapp",
                direction="out",
                content=(
                    f"Namaste {customers[0].name}! Thank you for shopping. "
                    "Your UPI bill receipt is confirmed."
                ),
                status="sent",
            ),
            Message(
                business_id=business_id,
                customer_id=customers[2].id,
                channel="whatsapp",
                direction="out",
                content=(
                    f"Namaste {customers[2].name}, gentle reminder for your pending "
                    "Udhaar invoice. Pay via UPI anytime!"
                ),
                status="queued",
            ),
        ]
    )

    biz = db.scalar(select(Business).where(Business.id == business_id))
    if biz and not biz.upi_id:
        biz.upi_id = "udyamshop@okaxis"

    db.commit()
    return {
        "products": len(created_products),
        "customers": len(customers),
        "invoices": inv_count,
    }
