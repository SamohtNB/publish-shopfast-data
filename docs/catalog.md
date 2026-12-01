# ShopFast — Data Catalog

This catalog inventories the published datasets for **ShopFast** (synthetic/fictional data) in `publish-shopfast-data`.

## Publication Scope

Only the **4 tables authorized by Thomas** and the derived **monthly reporting table** are included in this catalog:

| Dataset | Source | Published Scope | Removed Columns | Key Quality / Privacy Notes |
|---|---|---|---|---|
| `orders` | `orders.csv` | `status = delivered` only (`cancelled`, `pending`, `shipped` excluded) | `customer_id` | Verify consistency with `order_items` and `payments` |
| `order_items` | `order_items.csv` | Order lines aligned with published `delivered` orders | None | Check `order_id` referential integrity and line totals |
| `products` | `products.csv` | Full product catalogue (`is_active` `Y` and `N` kept) | `sku`, `supplier` | Normalize `category` casing/whitespace; check missing `unit_price_eur` |
| `payments` | `payments.csv` | `status = captured` only (`refunded` excluded) | `method`, `card_last4` | Payment method and last 4 card digits dropped for privacy |
| `monthly_sales_reporting` | Derived from `orders`, `order_items`, `products`, `payments` | Monthly aggregated reporting (`month`, `shipping_country`, normalized `category`) | No individual IDs (`customer_id` aggregated upstream) | Subject to data-quality review, agreed definitions, and minimum-group rule |

## Governance & Ownership

* **Data Nature:** Synthetic / generated training data (no real individuals).
* **Authorization:** Restricted to the 4 tables explicitly authorized by Thomas (`orders`, `order_items`, `products`, `payments`) and their monthly reporting aggregation.
* **Update Mode:** Regenerated when source extracts or cleaning/aggregation rules change.