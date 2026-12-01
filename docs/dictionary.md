# ShopFast — Data Dictionary (`monthly_sales_reporting`)

This dictionary defines every column of the published aggregated table `monthly_sales_reporting` (aligned with `schema.json`).

## Published Columns

| Column Name | Type | Format / Unit | Required | Constraints | Definition & Calculation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `month` | `string` | `YYYY-MM` | Yes | Regex `^\d{4}-\d{2}$`; range `2025-01` to `2026-11` | Calendar month of the eligible order. Orders with missing dates, invalid dates, or dates outside `2025-01-01`..`2026-11-30` (including `2027`) are excluded. |
| `shipping_country` | `string` | Standardized country code/name | Yes | Non-empty | Normalized shipping country recorded on eligible orders. |
| `product_category` | `string` | Normalized text | Yes | Non-empty | Standardized product category from `products` after trimming whitespace and normalizing casing. |
| `order_count` | `integer` | Count of orders | Yes | `>= 1` | Count of distinct, valid, eligible orders (`status = delivered`, excluding `canceled` and other non-delivered statuses) in the group. |
| `distinct_customer_count` | `integer` | Count of persons | Yes | `>= 10` | Deduplicated count of distinct customers represented in the group. Any group with fewer than 10 distinct customers is suppressed prior to release. |
| `sales_amount_eur` | `number` | `EUR` | Yes | Valid numeric amount | Sum of eligible order/line sales amounts in euros for the group, after excluding invalid/missing amounts and accounting for cancellation (`canceled`) and refund rules across source files. |

## Excluded & Prohibited Fields

The following fields and tables never appear in the published dataset:
- Direct identifiers: `customer_id`, `order_id`, `payment_id`, `ticket_id`, names, emails, phone numbers, postal addresses.
- Payment & commercial sensitive fields: payment `method`, `card_last4`, `sku`, `supplier`.
- Free-text fields and excluded source tables: `customers`, `support_tickets`, `marketing_campaign_export`.