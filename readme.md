# ShopFast — Published Data (`publish-shopfast-data`)

This repository contains published datasets for **ShopFast** (synthetic/fictional data) limited to the **4 tables authorized by Thomas**, plus a proposed **monthly aggregated reporting table**:
- `orders`
- `order_items`
- `products`
- `payments`
- `monthly_sales_reporting` *(aggregated monthly reporting view/table)*

---

## Scope and Rules Applied

### 1. `orders`
- **Filter:** keep only rows with `status = delivered` (exclude `cancelled`, `pending`, `shipped`).
- **Columns:** drop `customer_id`.

### 2. `order_items`
- **Scope:** keep every column (`order_item_id`, `order_id`, `product_id`, `quantity`, `unit_price_eur`) aligned with the published delivered orders scope.

### 3. `products`
- **Columns:** drop `sku` and `supplier`; keep `is_active` values (`Y` and `N`).
- **Cleaning / quality:** normalize `category` casing and whitespace (e.g., `Electronics`), and check missing `unit_price_eur` values.

### 4. `payments`
- **Filter:** keep only rows with `status = captured` (exclude `refunded`, etc.).
- **Columns:** drop `method` and `card_last4`.

### 5. `monthly_sales_reporting` *(Proposed Reporting Table)*
- **Reporting period:** monthly (`YYYY-MM`).
- **Candidate dimensions:** `month`, `shipping_country`, and normalized `category`.
- **Candidate measures:** `order_count` (based on `delivered` orders), `distinct_customer_count` (computed upstream before dropping `customer_id`), and `sales_amount_eur`.
- **Governance:** subject to data-quality review, agreed metric definitions (`delivered order`, `cancellations`, `refunds`, `sales amount`), and the minimum-group rule.

---

## Documentation

- [Data Catalog](docs/catalog.md) — Scope, dimensions/measures, and governance summary for all published datasets.
- [Data Dictionary](docs/dictionary.md) — Column names, types (`integer` IDs), filters, and dropped fields.
- [Business Glossary](docs/glossary.md) — Agreed definitions for `delivered order`, `cancellations`, `refunds`, `sales amount`, and `minimum-group rule`.
- [Governance & Cleaning Documentation](docs/docs.md) — Quality checks, privacy rules, upstream aggregation logic, and update workflow.

---

## Usage

- Place or generate the cleaned files for `products`, `orders`, `payments`, `order_items`, and `monthly_sales_reporting` following the rules above.