# ShopFast — Data Dictionary

Column-level reference for the **4 published tables** (`orders`, `order_items`, `products`, `payments`) and the **monthly reporting table** (`monthly_sales_reporting`).

## `orders`

* **Filter applied:** `status = delivered` (excludes `cancelled`, `pending`, `shipped`)
* **Dropped column:** `customer_id`

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `order_id` | integer | Unique identifier of the order | Join key to `order_items.order_id` and `payments.order_id` |
| `order_date` | date (`YYYY-MM-DD`) | Date when the order was placed | |
| `status` | string | Order lifecycle status | Restricted to `delivered` in published data |
| `channel` | string | Sales channel (`mobile_app`, `web`, `marketplace`, etc.) | |
| `shipping_country` | string | Destination country code (`FR`, `BE`, `ES`, `DE`, etc.) | |
| `total_amount_eur` | decimal (EUR) | Total order amount in euros | Check alignment with line items (`quantity * unit_price_eur`) |

## `order_items`

* **Scope:** Line items associated with published `delivered` orders.

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `order_item_id` | integer | Unique identifier of the order line | |
| `order_id` | integer | Referenced order identifier | Links to `orders.order_id` |
| `product_id` | integer | Referenced product identifier | Links to `products.product_id` |
| `quantity` | integer | Number of units ordered on this line | |
| `unit_price_eur` | decimal (EUR) | Unit price on the order line in euros | |

## `products`

* **Dropped columns:** `sku`, `supplier`

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `product_id` | integer | Unique product identifier | Join key to `order_items.product_id` |
| `product_name` | string | Display name of the product | |
| `category` | string | Product category | Normalize case and trailing spaces (e.g., `Electronics`) |
| `unit_price_eur` | decimal (EUR) | Catalogue unit price in euros | Handle or flag missing/null values |
| `is_active` | string (`Y` / `N`) | Whether the product is active in the catalogue | Both `Y` and `N` values are kept |

## `payments`

* **Filter applied:** `status = captured` (excludes `refunded` and non-captured statuses)
* **Dropped columns:** `method`, `card_last4`

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `payment_id` | integer | Unique payment identifier | |
| `order_id` | integer | Referenced order identifier | Links to `orders.order_id` |
| `payment_date` | date (`YYYY-MM-DD`) | Date of payment processing | |
| `amount` | decimal (EUR) | Payment amount | |
| `currency` | string | Payment currency code | `EUR` |
| `status` | string | Payment status | Restricted to `captured` in published data |

## `monthly_sales_reporting` *(Proposed Aggregated Table)*

* **Reporting period / grain:** Monthly (`month` × `shipping_country` × normalized `category`)
* **Privacy rule:** Subject to the minimum-group rule (suppress or group segments below the minimum threshold).

| Column | Type | Description | Notes / Rules |
|---|---|---|---|
| `month` | string / date (`YYYY-MM`) | Reporting month derived from `orders.order_date` | Candidate dimension |
| `shipping_country` | string | Destination country code (`FR`, `BE`, `ES`, `DE`, etc.) | Candidate dimension |
| `category` | string | Normalized product category (e.g., `Electronics`) | Candidate dimension (trimmed and case-standardized) |
| `order_count` | integer | Count of distinct `delivered` orders | Candidate measure |
| `distinct_customer_count` | integer | Count of unique customers | Candidate measure; computed upstream before dropping `customer_id` from `orders` |
| `sales_amount_eur` | decimal (EUR) | Total sales amount in euros for `delivered` orders | Candidate measure; calculation rule documented in `glossary.md` |