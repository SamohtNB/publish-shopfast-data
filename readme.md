# ShopFast — Published Data (`publish-shopfast-data`)

This repository contains published datasets for **ShopFast** (synthetic/fictional data) limited to the **4 tables authorized by Thomas**:
* `products`
* `orders`
* `payments`
* `order_items`

---

## Scope and Rules Applied

### 1. `orders`
* **Filter:** keep only rows with `status = delivered` (exclude `cancelled`, `pending`, `shipped`).
* **Columns:** drop `customer_id`.

### 2. `order_items`
* **Scope:** keep line items (`order_item_id`, `order_id`, `product_id`, `quantity`, `unit_price_eur`) aligned with the published orders scope.

### 3. `products`
* **Columns:** drop `sku` and `supplier`.
* **Cleaning / quality:** normalize `category` casing and whitespace (e.g., `Electronics`), check missing `unit_price_eur` values, and review active/inactive status (`is_active`).

### 4. `payments`
* **Filter:** keep only rows with `status = captured` (exclude `refunded`, etc.).
* **Columns:** drop `method`.

---

## Usage

* Place or generate the cleaned files for `products`, `orders`, `payments`, and `order_items` following the rules above.
* *(To be completed: specify here the exact file paths or script used to generate the published outputs.)*