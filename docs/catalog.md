# Data Catalog — ShopFast Sales Open Data

- **Status:** `Proposed`
- **Coverage Window:** `2025-01-01` to `2026-11-30`
- **Licence:** Licence Ouverte / Open Licence 2.0 (Etalab)

## Included Published Resources

| File Name | Grain / Dimensions | Measures | Notes |
| :--- | :--- | :--- | :--- |
| `monthly_sales_reporting.csv` | `month`, `shipping_country`, `product_category` | `order_count`, `distinct_customer_count`, `sales_amount_eur` | Monthly sales breakdown with distinct customer count (`>= 10` per group) |
| `country_sales_report.csv` | `shipping_country` | `order_count`, `sales_amount_eur` | Country-level totals (e.g., `BE`, `DE`, `ES`, `FR`) |
| `product_sales_per_country.csv` | `shipping_country`, `product_category` | `order_count`, `sales_amount_eur` | Country × normalized product category totals |
| `product_sales_report.csv` | `product_category` | `order_count`, `sales_amount_eur` | Normalized product category totals across scope |

## Excluded & Non-Published Sources

- **Excluded Tables (Never Published):** `customers`, `support_tickets`, `marketing_campaign_export`.
- **Internal Source Tables (Not Published as Raw/Masked Tables):** `orders` (filtered on `status = delivered`), `order_items`, `products`, and reconciled `payments`.