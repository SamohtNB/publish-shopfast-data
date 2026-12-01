# ShopFast — Published Data (`publish-shopfast-data`)

This repository contains published datasets for **ShopFast** (synthetic/fictional data) limited to the **4 tables authorized by Thomas**:
- `products`
- `orders`
- `payments`
- `order_items`

---

## Scope and Rules Applied

### 1. `orders`
- **Filter:** keep only rows with `status = delivered` (exclude `cancelled`, `pending`, `shipped`).
- **Columns:** drop `customer_id`.

### 2. `order_items`
- **Scope:** keep every column (`order_item_id`, `order_id`, `product_id`, `quantity`, `unit_price_eur`) aligned with the published orders scope.

### 3. `products`
- **Columns:** drop `sku` and `supplier`; keep `is_active` values (`Y` and `N`).
- **Cleaning / quality:** normalize `category` casing and whitespace (e.g., `Electronics`), and check missing `unit_price_eur` values.

### 4. `payments`
- **Filter:** keep only rows with `status = captured` (exclude `refunded`, etc.).
- **Columns:** drop `method` and `card_last4`.

---

## Documentation

- [Data Catalog](docs/catalog.md) — Scope and governance summary for the 4 published tables.
- [Data Dictionary](docs/dictionary.md) — Column names, types (`integer` IDs), filters, and dropped fields.
- [Business Glossary](docs/glossary.md) — Standard definitions for statuses and domain terms.
- [Governance & Cleaning Documentation](docs/docs.md) — Quality checks, privacy rules, and update workflow.

---

## Usage

- Place or generate the cleaned files for `products`, `orders`, `payments`, and `order_items` following the rules above.