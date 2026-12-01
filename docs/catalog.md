# ShopFast — Data Catalog

This catalog describes the open-data publication for **ShopFast** (synthetic project dataset) in `publish-shopfast-data`.

## Published Dataset (Open Data)

Only the aggregated monthly reporting dataset is scheduled for open publication, subject to final quality, privacy, and rights approval:

| Dataset ID | Title | Grain & Dimensions | Measures & Privacy Control | Internal Source Lineage |
| :--- | :--- | :--- | :--- | :--- |
| `monthly_sales_reporting` | ShopFast Monthly Sales Statistics | Monthly (`YYYY-MM`), `shipping_country`, normalized `product_category` | `order_count`, deduplicated `distinct_customer_count` (`>= 10`), `sales_amount_eur`; groups below 10 distinct customers suppressed | Derived from `orders`, `order_items`, `products` (and `payments` after reconciliation) |

No row-level `orders`, `order_items`, `products`, or `payments` records are published. The `customers`, `support_tickets`, and `marketing_campaign_export` tables are strictly excluded.

## Internal Source Inventory (Not Published)

| Source Table | Role in Pipeline | Inclusion & Cleaning Scope |
| :--- | :--- | :--- |
| `orders.csv` | Primary order source | Filtered to `2025-01-01` through `2026-11-30` (excluding 2027/invalid dates), deduplicated `order_id`, eligible orders (`status = delivered` per agreed metric rules) |
| `order_items.csv` | Order line items & quantities | Joined to eligible `orders`; checked for referential integrity (`order_id`, `product_id`) and valid quantities/prices |
| `products.csv` | Product category lookup | Used to map products to normalized `product_category` (trimmed/standardized casing); `sku` and `supplier` details excluded from publication |
| `payments.csv` | Reconciliation input only | Used only after verifying payment amounts and relationship to order totals (`status = captured` vs refunds); `method` and `card_last4` excluded |

## Governance & Distribution Metadata

- **Data Owner:** Thomas Masselles
- **Data Steward:** Truong Ho
- **Data Nature:** Synthetic / generated training data (no real individuals).
- **Temporal Coverage:** `2025-01-01` to `2026-11-30` (monthly reporting).
- **Proposed Licence:** Licence Ouverte / Open Licence 2.0 (Etalab) — `https://www.etalab.gouv.fr/licence-ouverte-open-licence/`
- **Publication Status:** `Proposed` (conditional on recorded CDO/CFO/Owner approval, rights confirmation, Frictionless validation, and privacy sign-off).