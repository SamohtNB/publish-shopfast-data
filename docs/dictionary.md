# Data Dictionary — ShopFast Sales Open Data

## Columns Across Published Tables

| Column Name | Type / Format | Applicable Files | Description & Business Rules |
| :--- | :--- | :--- | :--- |
| `month` | `string` (`YYYY-MM`) | `monthly_sales_reporting.csv` | Calendar month within `2025-01` to `2026-11` (`2025-01-01`–`2026-11-30`). |
| `shipping_country` | `string` (ISO 3166-1 alpha-2, e.g. `BE`, `DE`, `ES`, `FR`) | `monthly_sales_reporting.csv`, `country_sales_report.csv`, `product_sales_per_country.csv` | Delivery/shipping destination country code. |
| `product_category` | `string` (normalized category, e.g. `Beauty`, `Books`, `Electronics`, `Fashion`, `Home`, `Sports`) | `monthly_sales_reporting.csv`, `product_sales_per_country.csv`, `product_sales_report.csv` | Standardized product category derived from `products`. |
| `order_count` | `integer` (`>= 0`) | All 4 CSV files | Number of qualifying orders in the group. |
| `distinct_customer_count` | `integer` (`>= 10` when published) | `monthly_sales_reporting.csv` | Count of deduplicated distinct customers in the group (`k >= 10` threshold). |
| `sales_amount_eur` | `number` (decimal, `EUR`, `>= 0`) | All 4 CSV files | Aggregated sales amount in euros (`EUR`) after scope and reconciliation rules. |

## Scope, Order Status & Refunds

- Eligible orders follow `status = delivered` within `2025-01-01` to `2026-11-30`, using reconciled payment/order rules.
- Handling of `canceled` orders and refunds across source files is documented in `docs.md` and must remain consistent across all four exports.
- Note: `country_sales_report.csv`, `product_sales_per_country.csv`, and `product_sales_report.csv` do not include `month` or `distinct_customer_count` columns in their current structure; confirm with the Quality & Privacy Reviewer and Data Custodian that `k >= 10` suppression and differencing checks apply across all views.