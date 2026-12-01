# ShopFast — Business Glossary

Shared definitions for terms and statuses used across the published **ShopFast** tables.

* **Delivered Order (`orders.status = delivered`):** An order that has been delivered to the customer. Orders with statuses such as `cancelled`, `pending`, or `shipped` are excluded from the published `orders` dataset.
* **Captured Payment (`payments.status = captured`):** A payment transaction that has been successfully captured/settled. `refunded` (and uncaptured) payments are excluded from the published `payments` dataset.
* **Order Line (`order_items`):** An individual item row within an order, recording `product_id`, `quantity`, and `unit_price_eur`.
* **Active Product (`products.is_active`):** Flag indicating whether a product is active (`Y`) or inactive (`N`) in the product catalogue. Both values are retained in the published table.
* **Dropped / Excluded Columns:** Fields intentionally removed from the published tables (`customer_id` in `orders`, `sku` and `supplier` in `products`, `method` and `card_last4` in `payments`) based on scope and governance choices.
* **Authorized Scope:** The 4 tables (`orders`, `order_items`, `products`, `payments`) approved by Thomas for publication in this repository.