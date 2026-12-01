import csv
from pathlib import Path
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

BASE = Path(__file__).resolve().parents[1]
SOURCE = BASE / "database"
OUTPUT = BASE / "output"

MIN_CUSTOMERS = 10
START = date(2025, 1, 1)
END = date(2026, 11, 30)

PUBLISHED = OUTPUT / "published"
VALIDATION = OUTPUT / "validation"


def read_csv(name):
    with (SOURCE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(folder, name, columns, rows):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def read_date(value):
    try:
        return date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def read_amount(value):
    try:
        amount = Decimal((value or "").strip())
    except InvalidOperation:
        return None
    return amount if amount.is_finite() else None


def person_key(customer_id, customers):
    # same person = same email, otherwise same full name
    c = customers.get(customer_id)
    if not c:
        return "customer:" + customer_id
    email = "".join((c.get("email") or "").split()).lower()
    if email:
        return "email:" + email
    name = " ".join(
        p for p in (
            (c.get("first_name") or "").strip().casefold(),
            (c.get("last_name") or "").strip().casefold(),
        ) if p
    )
    return "name:" + name if name else "customer:" + customer_id


print("Preparing ShopFast publication")

customers = {r["customer_id"].strip(): r for r in read_csv("customers.csv")}

# products
products = {}
product_rows = []
for r in read_csv("products.csv"):
    pid = r["product_id"].strip()
    cat = (r["category"] or "").strip().title()
    products[pid] = cat
    product_rows.append({
        "product_id": pid,
        "product_name": r["product_name"],
        "category": cat,
        "unit_price_eur": r["unit_price_eur"],
        "is_active": r["is_active"].strip().upper(),
    })
write_csv(PUBLISHED, "products.csv",
          ["product_id", "product_name", "category", "unit_price_eur", "is_active"],
          product_rows)

# delivered orders inside the window, amount > 0
orders = {}
order_rows = []
for r in read_csv("orders.csv"):
    oid = r["order_id"].strip()
    if oid in orders:
        continue
    d = read_date(r["order_date"])
    amount = read_amount(r["total_amount_eur"])
    if (r["status"].strip().lower() != "delivered"
            or d is None or not (START <= d <= END)
            or amount is None or amount <= 0):
        continue

    country = r["shipping_country"].strip().upper()
    orders[oid] = {
        "month": d.strftime("%Y-%m"),
        "country": country,
        "person": person_key(r["customer_id"].strip(), customers),
    }
    order_rows.append({
        "order_id": oid,
        "order_date": d.isoformat(),
        "status": "delivered",
        "channel": r["channel"],
        "shipping_country": country,
        "total_amount_eur": str(amount),
    })
write_csv(PUBLISHED, "orders.csv",
          ["order_id", "order_date", "status", "channel", "shipping_country", "total_amount_eur"],
          order_rows)

# order items tied to a kept order
item_rows = []
seen = set()
for r in read_csv("order_items.csv"):
    iid = r["order_item_id"].strip()
    if iid in seen:
        continue
    seen.add(iid)
    if r["order_id"].strip() in orders:
        item_rows.append({
            "order_item_id": iid,
            "order_id": r["order_id"].strip(),
            "product_id": r["product_id"],
            "quantity": r["quantity"],
            "unit_price_eur": r["unit_price_eur"],
        })
write_csv(PUBLISHED, "order_items.csv",
          ["order_item_id", "order_id", "product_id", "quantity", "unit_price_eur"],
          item_rows)

# captured EUR payments
payment_rows = []
seen = set()
for r in read_csv("payments.csv"):
    pid = r["payment_id"].strip()
    if pid in seen:
        continue
    seen.add(pid)
    amount = read_amount(r["amount"])
    if (r["status"].strip().lower() == "captured"
            and r["currency"].strip().upper() == "EUR"
            and amount is not None):
        payment_rows.append({
            "payment_id": pid,
            "order_id": r["order_id"],
            "payment_date": r["payment_date"],
            "amount": str(amount),
            "currency": "EUR",
            "status": "captured",
        })
write_csv(PUBLISHED, "payments.csv",
          ["payment_id", "order_id", "payment_date", "amount", "currency", "status"],
          payment_rows)

# monthly aggregation
groups = defaultdict(lambda: {"orders": set(), "people": set(), "sales": Decimal("0")})
for r in read_csv("order_items.csv"):
    oid = r["order_id"].strip()
    if oid not in orders:
        continue
    try:
        qty = int(r["quantity"])
    except ValueError:
        continue
    price = read_amount(r["unit_price_eur"])
    cat = products.get(r["product_id"].strip())
    if qty <= 0 or price is None or price < 0 or not cat:
        continue

    o = orders[oid]
    g = groups[(o["month"], o["country"], cat)]
    g["orders"].add(oid)
    g["people"].add(o["person"])
    g["sales"] += qty * price

# mask small groups
publication, suppressed = [], []
for (month, country, cat), g in sorted(groups.items()):
    n = len(g["people"])
    if n < MIN_CUSTOMERS:
        suppressed.append({
            "month": month,
            "shipping_country": country,
            "category": cat,
            "distinct_customer_count": n,
        })
        continue
    publication.append({
        "month": month,
        "shipping_country": country,
        "category": cat,
        "order_count": len(g["orders"]),
        "distinct_customer_count": n,
        "sales_amount_eur": str(g["sales"].quantize(Decimal("0.01"))),
    })

write_csv(PUBLISHED, "monthly_sales_reporting.csv",
          ["month", "shipping_country", "category", "order_count",
           "distinct_customer_count", "sales_amount_eur"],
          publication)

write_csv(VALIDATION, "suppressed_groups.csv",
          ["month", "shipping_country", "category", "distinct_customer_count"],
          suppressed)

print(len(publication), "published groups")
print(len(suppressed), "suppressed groups")