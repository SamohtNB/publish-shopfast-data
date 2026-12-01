# ShopFast — Governance & Cleaning Documentation

Technical notes explaining how the published datasets and monthly reporting table in `publish-shopfast-data` are prepared from the 4 authorized tables (`orders`, `order_items`, `products`, `payments`).

## 1. Filtering & Column Rules (Base Tables)

* **`orders`:** Filter to `status = delivered` (excluding `cancelled`, `pending`, `shipped`) and drop `customer_id`.
* **`order_items`:** Keep all columns (`order_item_id`, `order_id`, `product_id`, `quantity`, `unit_price_eur`) aligned with `delivered` orders.
* **`products`:** Drop `sku` and `supplier`; keep `is_active` values (`Y` and `N`).
* **`payments`:** Filter to `status = captured` (excluding `refunded`) and drop `method` and `card_last4`.

## 2. Monthly Reporting Table (`monthly_sales_reporting`)

* **Period & Dimensions:** Monthly grain (`YYYY-MM`), grouped by `month`, `shipping_country`, and normalized `category`.
* **Measures:**
  * `order_count`: distinct count of `delivered` orders.
  * `distinct_customer_count`: distinct count of customers (`COUNT(DISTINCT customer_id)`), **computed upstream from raw `orders` before `customer_id` is dropped** from the published `orders` table.
  * `sales_amount_eur`: total EUR sales for `delivered` orders (excluding cancellations and refunds).
* **Pre-publication Governance Gates:**
  1. Reconcile `orders.total_amount_eur` against `SUM(order_items.quantity * order_items.unit_price_eur)` and `payments.amount` during data-quality review.
  2. Enforce the **minimum-group rule** across `(month, shipping_country, category)` cells before publishing.

## 3. Data Quality & Privacy Checks

* **Category standardization (`products.category`):** Trim whitespace and standardize casing (for example, merging `"Electronics"`, `"Electronics "`, and `"electronics"` into `"Electronics"`).
* **Missing values:** Check `unit_price_eur` in `products` (for example, missing price rows) before aggregating by `category`.
* **Privacy minimization:** `customer_id` (`orders`) and `method` / `card_last4` (`payments`) are dropped prior to publication; `distinct_customer_count` is published only as an aggregate subject to the minimum-group rule.
* **Referential consistency:** Verify that `order_id` values across `orders`, `order_items`, and `payments` match cleanly after applying `status = delivered` and `status = captured` filters.

## 4. Workflow to Update

1. Update the cleaned files or transformation/aggregation script for `orders`, `order_items`, `products`, `payments`, and `monthly_sales_reporting`.
2. Update `docs/dictionary.md`, `docs/catalog.md`, `docs/glossary.md`, and `README.md` if any rule, threshold, or output path changes.
3. Commit and push your changes via GitHub Desktop.