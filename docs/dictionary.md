# ShopFast — Data Dictionary

Column-level reference for the **4 published tables** (`orders`, `order_items`, `products`, `payments`).

## `orders`

* **Filter applied:** `status = delivered` (excludes `cancelled`, `pending`, `shipped`, etc.)
* **Dropped column:** `customer_id`

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `order_id` | integer / string | Unique identifier of the order | Join key to `order_items.order_id` and `payments.order_id` |
| `order_date` | date (`YYYY-MM-DD`) | Date when the order was placed | |
| `status` | string | Order lifecycle status | Restricted to `delivered` in published data |
| `channel` | string | Sales channel (`mobile_app`, `web`, `marketplace`, etc.) | |
| `shipping_country` | string | Destination country code (`FR`, `BE`, `ES`, `DE`, etc.) | |
| `total_amount_eur` | decimal (EUR) | Total order amount in euros | Check alignment with line items (`quantity * unit_price_eur`) |

## `order_items`

* **Scope:** Line items associated with published orders.

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `order_item_id` | integer | Unique identifier of the order line | |
| `order_id` | integer / string | Referenced order identifier | Should match published `orders.order_id` |
| `product_id` | integer / string | Referenced product identifier | Links to `products.product_id` |
| `quantity` | integer | Number of units ordered on this line | |
| `unit_price_eur` | decimal (EUR) | Unit price on the order line in euros | |

## `products`

* **Dropped columns:** `sku`, `supplier`

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `product_id` | integer / string | Unique product identifier | Join key to `order_items.product_id` |
| `product_name` | string | Display name of the product | |
| `category` | string | Product category | Normalize case and trailing spaces (e.g., `Electronics`) |
| `unit_price_eur` | decimal (EUR) | Catalogue unit price in euros | Handle or flag missing/null values |
| `is_active` | string (`Y` / `N`) | Whether the product is active in the catalogue | Clarify whether inactive (`N`) products stay published |

## `payments`

* **Filter applied:** `status = captured` (excludes `refunded` and non-captured statuses)
* **Dropped column:** `method`

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `payment_id` | integer / string | Unique payment identifier | |
| `order_id` | integer / string | Referenced order identifier | Links to `orders.order_id` |
| `payment_date` | date (`YYYY-MM-DD`) | Date of payment processing | |
| `amount` | decimal (EUR) | Payment amount | |
| `currency` | string | Payment currency code | `EUR` |
| `card_last4` | string | Last 4 digits of payment card (when applicable) | Empty for non-card payments; verify privacy rule |
| `status` | string | Payment status | Restricted to `captured` in published data |