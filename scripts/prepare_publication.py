import csv
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

BASE = Path(__file__).resolve().parents[1]
SOURCE = BASE / "database"
OUTPUT = BASE / "output"

MIN_CUSTOMERS = 10
START = date(2025, 1, 1)
END = date(2026, 11, 30)

CANDIDATES = OUTPUT / "candidates"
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

# Products are only used to map product IDs to normalized categories.
products = {}
for r in read_csv("products.csv"):
    pid = r["product_id"].strip()
    cat = (r["category"] or "").strip().title()
    products[pid] = cat

# Eligible delivered orders inside the window, with unique IDs and known customers.
orders = {}
source_orders = read_csv("orders.csv")
order_id_counts = Counter((r.get("order_id") or "").strip() for r in source_orders)
for r in source_orders:
    oid = r["order_id"].strip()
    customer_id = (r.get("customer_id") or "").strip()
    if not oid or order_id_counts[oid] != 1 or not customer_id or customer_id not in customers:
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
        "person": person_key(customer_id, customers),
    }

# Aggregate sales at each report's full set of dimensions.
reports = {
    "monthly_sales_reporting": (("month", "country", "category"), ["month", "shipping_country", "product_category"]),
    "country_sales_report": (("country",), ["shipping_country"]),
    "category_sales_report": (("category",), ["product_category"]),
    "category_sales_per_country": (("country", "category"), ["shipping_country", "product_category"]),
}
groups = {
    name: defaultdict(lambda: {"orders": set(), "people": set(), "sales": Decimal("0")})
    for name in reports
}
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
    values = {"month": o["month"], "country": o["country"], "category": cat}
    for name, (dimensions, _) in reports.items():
        key = tuple(values[dimension] for dimension in dimensions)
        group = groups[name][key]
        group["orders"].add(oid)
        group["people"].add(o["person"])
        group["sales"] += qty * price

# Suppress groups below k and write aggregate candidates for reviewer approval.
monthly_candidate = []
suppressed_monthly = []
suppressed_counts = []
for name, (dimensions, output_dimensions) in reports.items():
    rows = []
    for key, group in sorted(groups[name].items()):
        customer_count = len(group["people"])
        values = dict(zip(output_dimensions, key))
        if name == "monthly_sales_reporting":
            month, country, category = key
            monthly_candidate.append({
                "month": month,
                "shipping_country": country,
                "category": category,
                "order_count": len(group["orders"]),
                "distinct_customer_count": customer_count,
                "sales_amount_eur": str(group["sales"].quantize(Decimal("0.01"))),
            })
        if customer_count < MIN_CUSTOMERS:
            suppressed_counts.append({
                "report": name,
                "distinct_customer_count": customer_count,
            })
            if name == "monthly_sales_reporting":
                suppressed_monthly.append({
                    "month": month,
                    "shipping_country": country,
                    "category": category,
                    "distinct_customer_count": customer_count,
                })
            continue

        values.update({
            "order_count": len(group["orders"]),
            "sales_amount_eur": str(group["sales"].quantize(Decimal("0.01"))),
        })
        rows.append(values)

    columns = output_dimensions + ["order_count", "sales_amount_eur"]
    write_csv(CANDIDATES, name + ".csv", columns, rows)

# Remove old exports produced by earlier versions of this script.
for name in (
    "orders.csv",
    "order_items.csv",
    "products.csv",
    "payments.csv",
    "monthly_sales_reporting.csv",
):
    old_export = OUTPUT / "published" / name
    if old_export.exists():
        old_export.unlink()

# Bradly's checker expects the monthly candidate to include the internal k count.
write_csv(SOURCE, "monthly_sales_reporting_candidate.csv",
          ["month", "shipping_country", "category", "order_count",
           "distinct_customer_count", "sales_amount_eur"],
          monthly_candidate)
write_csv(VALIDATION, "suppressed_groups.csv",
          ["month", "shipping_country", "category", "distinct_customer_count"],
          suppressed_monthly)
write_csv(VALIDATION, "suppression_summary.csv",
          ["report", "distinct_customer_count"],
          suppressed_counts)

print("Created", len(reports), "aggregate reports")
print("Monthly groups checked:", len(monthly_candidate))
print("Monthly groups suppressed:", len(suppressed_monthly))
print("Cross-report differencing review is still required before publication.")