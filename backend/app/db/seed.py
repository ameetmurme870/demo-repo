"""Synthetic demo data & starter catalog seeder (Section 15 & 9D-1)."""

import random
import uuid
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (
    Business,
    CatalogTemplate,
    Customer,
    Festival,
    Invoice,
    InvoiceItem,
    Payment,
    Product,
    StockMovement,
    Supplier,
    SupplierPrice,
    User,
)

STARTER_CATALOGS: dict[str, list[tuple[str, str, str, float, str]]] = {
    "kirana": [
        ("Basmati Rice", "Grains", "kg", 5.0, "1006"),
        ("Whole Wheat Atta", "Grains", "kg", 0.0, "1101"),
        ("Toor Dal", "Pulses", "kg", 0.0, "0713"),
        ("Sunflower Oil", "Oils", "L", 5.0, "1512"),
        ("Amul Taaza Milk", "Dairy", "pkt", 0.0, "0401"),
        ("Refined Sugar", "Staples", "kg", 5.0, "1701"),
        ("Tata Salt", "Staples", "pkt", 0.0, "2501"),
        ("Parle-G Biscuit", "Snacks", "pkt", 18.0, "1905"),
        ("Maggi Noodles", "Snacks", "pkt", 12.0, "1902"),
        ("Lifebuoy Soap", "Personal Care", "pcs", 18.0, "3401"),
    ],
    "pharmacy": [
        ("Paracetamol 500mg", "Pain Relief", "strip", 12.0, "3004"),
        ("ORS Electrolyte", "Hydration", "pkt", 12.0, "3004"),
        ("Cough Syrup 100ml", "Cold & Flu", "btl", 12.0, "3004"),
        ("Bandage Roll", "First Aid", "pcs", 12.0, "3005"),
        ("Digital Thermometer", "Devices", "pcs", 18.0, "9025"),
    ],
    "salon": [
        ("Haircut & Styling", "Services", "svc", 18.0, "9997"),
        ("Hair Spa Treatment", "Services", "svc", 18.0, "9997"),
        ("Anti-Dandruff Shampoo", "Hair Care", "btl", 18.0, "3305"),
        ("Beard Trim & Shave", "Services", "svc", 18.0, "9997"),
    ],
    "restaurant": [
        ("Masala Dosa", "South Indian", "plate", 5.0, "9963"),
        ("Veg Thali", "Meals", "plate", 5.0, "9963"),
        ("Filter Coffee", "Beverages", "cup", 5.0, "9963"),
        ("Paneer Butter Masala", "Main Course", "plate", 5.0, "9963"),
    ],
    "boutique": [
        ("Cotton Kurti", "Ethnic Wear", "pcs", 5.0, "6204"),
        ("Silk Dupatta", "Accessories", "pcs", 5.0, "6214"),
        ("Printed Saree", "Ethnic Wear", "pcs", 5.0, "5208"),
        ("Denim Jeans", "Western Wear", "pcs", 12.0, "6203"),
    ],
}

FESTIVALS = [
    ("Pongal / Makar Sankranti", date(2027, 1, 14), "IN", {"Grains": 1.4, "Dairy": 1.3}),
    ("Holi", date(2027, 3, 22), "IN", {"Snacks": 1.6, "Beverages": 1.5}),
    ("Eid-ul-Fitr", date(2027, 3, 10), "IN", {"Grains": 1.5, "Ethnic Wear": 1.8}),
    ("Onam", date(2027, 8, 25), "KL", {"Grains": 1.5, "Oils": 1.4}),
    ("Diwali", date(2026, 11, 8), "IN", {"Snacks": 1.8, "Oils": 1.6, "Ethnic Wear": 2.0}),
]


def seed_reference_data(db: Session) -> None:
    """Seed starter catalogs and festival calendar if empty."""
    if not db.scalar(select(CatalogTemplate.id).limit(1)):
        for btype, items in STARTER_CATALOGS.items():
            for name, cat, unit, gst, hsn in items:
                db.add(
                    CatalogTemplate(
                        business_type=btype,
                        name=name,
                        category=cat,
                        default_unit=unit,
                        gst_rate=gst,
                        hsn=hsn,
                    )
                )
    if not db.scalar(select(Festival.id).limit(1)):
        for name, fdate, region, boosts in FESTIVALS:
            db.add(Festival(name=name, date=fdate, region=region, category_boosts=boosts))
    db.flush()


def seed_demo_business(db: Session, seed_val: int = 42) -> uuid.UUID:
    """Seed 1 complete demo business with 200 products, 100 customers, 5 suppliers & scenarios."""
    seed_reference_data(db)

    existing = db.scalar(
        select(Business.id).where(Business.name == "Sharma Kirana & General Store")
    )
    if existing:
        return existing

    rng = random.Random(seed_val)  # noqa: S311
    from faker import Faker

    fake = Faker("en_IN")
    fake.seed_instance(seed_val)

    biz = Business(
        name="Sharma Kirana & General Store",
        type="kirana",
        gstin="29ABCDE1234F1Z5",
        address="14 MG Road, Indiranagar, Bengaluru",
        upi_id="sharmakirana@okicici",
        spend_limit=5000.0,
        language="en",
    )
    db.add(biz)
    db.flush()

    owner = User(
        business_id=biz.id,
        name="Ramesh Sharma",
        phone="+919800000001",
        email="ramesh@sharmakirana.in",
        role="owner",
        language="hi",
        password_hash=hash_password("DemoOwner#2026"),
    )
    cashier = User(
        business_id=biz.id,
        name="Suresh Kumar",
        phone="+919800000002",
        role="cashier",
        language="kn",
        password_hash=hash_password("DemoCashier#2026"),
    )
    db.add_all([owner, cashier])

    suppliers = [
        Supplier(
            business_id=biz.id,
            name=name,
            phone=f"+91981000000{i}",
            lead_time_days=rng.randint(1, 4),
            rating=round(rng.uniform(3.8, 4.9), 1),
        )
        for i, name in enumerate(
            [
                "Kaveri Wholesale Traders",
                "Metro Cash & Carry",
                "Nandini Dairy Distributors",
                "Sri Lakshmi FMCG",
                "Bengaluru Grain Mart",
            ],
            start=1,
        )
    ]
    db.add_all(suppliers)
    db.flush()

    # 200 products (first 10 from kirana catalog + 190 realistic variants)
    products: list[Product] = []
    base_items = STARTER_CATALOGS["kirana"]
    for idx in range(200):
        if idx < len(base_items):
            name, cat, unit, gst, hsn = base_items[idx]
        else:
            tag = rng.choice(["Pack", "Gold", "Fresh", "Classic", "Plus"])
            name = f"{fake.word().title()} {tag} {idx}"
            cat = rng.choice(
                ["Grains", "Snacks", "Dairy", "Beverages", "Personal Care", "Cleaning"]
            )
            unit = rng.choice(["pcs", "pkt", "kg", "L"])
            gst = rng.choice([0.0, 5.0, 12.0, 18.0])
            hsn = str(rng.randint(1000, 9999))

        cost = round(rng.uniform(15.0, 220.0), 2)
        price = round(cost * rng.uniform(1.12, 1.35), 2)
        stock = float(rng.randint(15, 120))
        expiry = date.today() + timedelta(days=rng.randint(45, 360))

        # Planted scenarios
        if idx in (0, 4, 8):  # Low stock
            stock = 2.0
        elif idx in (1, 5):  # Near expiry
            expiry = date.today() + timedelta(days=5)
        elif idx == 10:  # Dead stock (no sales)
            stock = 45.0

        sup = suppliers[idx % len(suppliers)]
        prod = Product(
            business_id=biz.id,
            sku=f"KIR-{idx + 1:04d}",
            barcode=f"8901000{idx + 1:05d}",
            name=name,
            category=cat,
            unit=unit,
            price=price,
            cost_price=cost,
            gst_rate=gst,
            hsn=hsn,
            stock_qty=stock,
            reorder_point=8.0,
            reorder_qty=30.0,
            expiry_date=expiry,
            supplier_id=sup.id,
        )
        products.append(prod)
    db.add_all(products)
    db.flush()

    for p in products[:50]:
        for s in suppliers[:2]:
            db.add(
                SupplierPrice(
                    business_id=biz.id,
                    supplier_id=s.id,
                    product_id=p.id,
                    price=round(p.cost_price * rng.uniform(0.95, 1.08), 2),
                )
            )

    # 100 customers
    langs = ["en", "hi", "kn", "ta"]
    segments = ["frequent", "high_value", "dormant", "new"]
    customers: list[Customer] = []
    for idx in range(100):
        cust = Customer(
            business_id=biz.id,
            name="Ramesh Patel" if idx == 0 else fake.name(),
            phone=f"+91990000{idx:04d}",
            language=langs[idx % 4],
            segment=segments[idx % 4],
            credit_limit=2000.0 if idx < 20 else 500.0,
            trust_score=35.0 if idx == 0 else round(rng.uniform(55.0, 95.0), 1),
            consent_whatsapp=(idx % 5 != 0),
            consent_at=datetime.now(UTC) if idx % 5 != 0 else None,
        )
        customers.append(cust)
    db.add_all(customers)
    db.flush()

    # 6 months of transactions + planted anomalies (below-cost sale, odd discount, overdue)
    now = datetime.now(UTC)
    for inv_idx in range(180):
        days_ago = rng.randint(1, 180)
        # Plant a sales-drop week (days 8..14 ago have fewer bills)
        if 8 <= days_ago <= 14 and inv_idx % 3 != 0:
            days_ago = rng.randint(15, 180)

        inv_date = now - timedelta(days=days_ago)
        cust = customers[inv_idx % len(customers)]
        chosen = rng.sample([p for p in products if p.sku != "KIR-0011"], k=rng.randint(1, 4))

        subtotal = 0.0
        tax = 0.0
        discount = 0.0
        items_to_add: list[InvoiceItem] = []

        for p_idx, prod in enumerate(chosen):
            qty = float(rng.randint(1, 5))
            unit_price = prod.price
            if inv_idx == 5 and p_idx == 0:
                # Planted below-cost sale for money-leak detector
                unit_price = round(prod.cost_price * 0.8, 2)
            line_sub = round(qty * unit_price, 2)
            line_tax = round(line_sub * (prod.gst_rate / 100.0), 2)
            subtotal += line_sub
            tax += line_tax
            items_to_add.append(
                InvoiceItem(
                    business_id=biz.id,
                    invoice_id=uuid.uuid4(),  # replaced below
                    product_id=prod.id,
                    qty=qty,
                    unit_name=prod.unit,
                    unit_price=unit_price,
                    gst_rate=prod.gst_rate,
                    line_total=round(line_sub + line_tax, 2),
                )
            )

        if inv_idx == 6:
            discount = round(subtotal * 0.45, 2)  # Planted unusual discount

        total = round(max(0.0, subtotal + tax - discount), 2)
        is_overdue = inv_idx in (0, 1, 2)
        status = "overdue" if is_overdue else "paid"
        paid = 0.0 if is_overdue else total

        inv = Invoice(
            business_id=biz.id,
            invoice_no=f"INV-2026-{inv_idx + 1:04d}",
            customer_id=customers[0].id if is_overdue else cust.id,
            date=inv_date,
            subtotal=round(subtotal, 2),
            tax=round(tax, 2),
            discount=discount,
            total=total,
            paid_amount=paid,
            status=status,
            created_by="user",
            idempotency_key=f"seed-inv-{inv_idx + 1}",
        )
        db.add(inv)
        db.flush()

        for item in items_to_add:
            item.invoice_id = inv.id
            db.add(item)

        if not is_overdue:
            db.add(
                Payment(
                    business_id=biz.id,
                    invoice_id=inv.id,
                    amount=total,
                    method=rng.choice(["cash", "upi"]),
                    verification_status="verified",
                    date=inv_date,
                )
            )

    # Planted stock mismatch anomaly
    db.add(
        StockMovement(
            business_id=biz.id,
            product_id=products[2].id,
            change_qty=-12.0,
            reason="adjustment",
        )
    )
    db.commit()
    return biz.id


def run_seed() -> None:
    """CLI entry point for seeding."""
    with SessionLocal() as db:
        biz_id = seed_demo_business(db)
        print(f"Seeded demo business: {biz_id}")


if __name__ == "__main__":
    # Ensure local SQLite tables exist when running standalone
    import app.models  # noqa: F401
    from app.db.session import Base, engine

    Base.metadata.create_all(bind=engine)
    run_seed()
