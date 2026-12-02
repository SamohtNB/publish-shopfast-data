# ShopFast Sales Open Data — Steward Documentation

- **Dataset Status:** `Proposed` (pending final release checks, approvals, and sign-off)
- **Reporting Period:** `2025-01-01` to `2026-11-30` (out-of-period records such as `2027` are excluded)
- **Target Portal:** `data.gouv.fr`
- **Licence:** Licence Ouverte / Open Licence 2.0 (Etalab)

## Published Deliverables (Aggregated Statistics Only)

No raw row-level tables or personal/sensitive fields are published. Raw tables (`orders`, `order_items`, `products`, `payments`) remain internal, and `customers`, `support_tickets`, and `marketing_campaign_export` are completely excluded.

The open-data package covers four aggregated CSV deliverables:
1. `monthly_sales_reporting.csv` — Aggregated by `month`, `shipping_country`, and normalized `product_category` (`order_count`, `distinct_customer_count`, `sales_amount_eur`).
2. `country_sales_report.csv` — Aggregated by `shipping_country` (`order_count`, `sales_amount_eur`).
3. `product_sales_per_country.csv` — Aggregated by `shipping_country` and normalized `product_category` (`order_count`, `sales_amount_eur`).
4. `product_sales_report.csv` — Aggregated by normalized `product_category` (`order_count`, `sales_amount_eur`).

## Team Roles

- **Data Owner:** Thomas Masselles (defines publication scope; approves final publication)
- **Data Steward:** Stephane Ho (defines schema and metadata; documents reuse terms)
- **Data Custodian:** Justine Roecker (prepares reproducible export; maintains versions and execution logs)
- **Quality & Privacy Reviewer:** Bradly Brun Abeng (verifies `k >= 10` and suppression rules; produces validation report)

## Validation & Reuse

- Validate CSV files against Table Schema with Frictionless:
  ```bash
  frictionless validate monthly_sales_reporting.csv --schema schema.json