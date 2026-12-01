# ShopFast — Data Catalog

This catalog inventories the published datasets for **ShopFast** (synthetic/fictional data) in `publish-shopfast-data`.

## Publication Scope

Only the **4 tables authorized by Thomas** are included in this catalog:

| Dataset | Source | Published Scope | Removed Columns | Key Quality / Privacy Notes |
|---|---|---|---|---|
| `orders` | `orders.csv` | `status = delivered` only (`cancelled`, `pending`, `shipped` excluded) | `customer_id` | Verify consistency with `order_items` and `payments` |
| `order_items` | `order_items.csv` | Order lines aligned with published orders | None | Check `order_id` referential integrity and line totals |
| `products` | `products.csv` | Product catalogue records | `sku`, `supplier` | Normalize `category` casing/whitespace; check missing `unit_price_eur` and `is_active = N` |
| `payments` | `payments.csv` | `status = captured` only (`refunded` excluded) | `method` | Review `card_last4` handling before sharing |

## Governance & Ownership

* **Data Nature:** Synthetic / generated training data (no real individuals).
* **Authorization:** Limited to the 4 tables explicitly authorized by Thomas.
* **Update Mode:** Regenerated when source extracts or cleaning rules change.