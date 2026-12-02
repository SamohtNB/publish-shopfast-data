# Data Catalog — ShopFast Sales Open Data

- **Status:** `Proposed`
- **Coverage Window:** `2025-01-01` to `2026-11-30`
- **Licence:** Licence Ouverte / Open Licence 2.0 (Etalab)
- **Candidate CSV Path:** `output\candidates`
- **Schemas Path:** `schema` (e.g., `schema\schema.json`)

## Included Published Resources

| File Name | Grain / Dimensions | Measures | Schema File | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `monthly_sales_reporting.csv` | `month`, `shipping_country`, `product_category` | `order_count`, `sales_amount_eur` | `schema\schema.json` | Monthly sales breakdown within `2025-01`–`2026-11` |
| `country_sales_report.csv` | `shipping_country` | `order_count`, `sales_amount_eur` | `schema\schema_country_sales_report.json` | Country-level totals (e.g., `BE`, `DE`, `ES`, `FR`) |
| `category_sales_per_country.csv` | `shipping_country`, `product_category` | `order_count`, `sales_amount_eur` | `schema\schema_category_sales_per_country.json` | Country × normalized product category totals |
| `category_sales_report.csv` | `product_category` | `order_count`, `sales_amount_eur` | `schema\schema_category_sales_report.json` | Normalized product category totals across scope |

## Excluded & Non-Published Sources

- **Excluded Tables (Never Published):** `customers`, `support_tickets`, `marketing_campaign_export`.
- **Internal Source Tables (Not Published as Raw/Masked Tables):** `orders` (filtered on `status = delivered`), `order_items`, `products`, and reconciled `payments`.