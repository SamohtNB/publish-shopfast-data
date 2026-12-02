# Governance & Technical Documentation — ShopFast Sales Open Data

## 1. Publication Perimeter & Sources
- **Time Window:** `2025-01-01` through `2026-11-30`. Any data outside this window (such as `2027`) is out of scope and excluded.
- **Approved Internal Inputs:** `orders` (`status = delivered`), `order_items`, `products`, and reconciled `payments`.
- **Prohibited / Excluded Data:** `customers`, `support_tickets`, and `marketing_campaign_export` are excluded; no raw tables or row-level identifiers/free text are published.

## 2. Business Rules (`delivered`, `canceled`, Refunds)
- Qualifying sales metrics are anchored on delivered orders (`status = delivered`) within the reporting period, using reconciled `payments`.
- Any `canceled` records or refunds appearing across source tables are governed by explicit pipeline rules so that counts and euro totals (`sales_amount_eur`) do not double-count or misrepresent net/delivered activity.

## 3. Privacy, `k >= 10` & Differencing Controls
- Published groups must satisfy `distinct_customer_count >= 10` (deduplicated distinct customers), with small groups suppressed.
- Because `country_sales_report.csv`, `product_sales_per_country.csv`, and `product_sales_report.csv` aggregate by country, category, or country × category without a `month` or `distinct_customer_count` column, cross-table differencing risks must be verified alongside `monthly_sales_reporting.csv`.
- A `k >= 10` threshold is a minimum control and does not eliminate all residual re-identification or inference risks.

## 4. Release Gates (`Proposed` -> Published)
Publication remains `Proposed` until:
1. All data quality and schema checks (`frictionless validate`) pass.
2. The Quality & Privacy Reviewer (`Bradly Brun Abeng`) completes the validation report covering `k >= 10`, suppression, and differencing.
3. Publication rights, payment/third-party terms, and **Licence Ouverte / Open Licence 2.0 (Etalab)** attribution terms are verified.
4. The Data Owner (`Thomas Masselles`) and required approvers record formal approval.