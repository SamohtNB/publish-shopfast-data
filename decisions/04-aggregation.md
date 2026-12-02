# Aggregation and Anonymization of Published Reports

## Scope and Common Rules

This document describes the fields and processing rules for the **four confirmed aggregated reports**: `monthly_sales_reporting`, `country_sales_report`, `category_sales_report`, and `category_sales_per_country`.

`monthly_sales_reporting` is already documented in the repository's data dictionary. The other three reports are proposed structures. Reports other than the monthly report cover the publication period specified in the metadata (currently `2025-01` to `2026-11`); they contain no order-level details.

No customer, order, line-item, payment, or product identifiers must be published. Source data is used for upstream calculations and is not included in these reports. Sales are calculated according to the validated rules for eligible orders, refunds, and reconciliation.

The **k ≥ 10** threshold applies to the number of distinct people in each published cell, after deduplication and across the **full combination of dimensions** in the report. Rare values may be grouped as “Other” or suppressed; the k check must be repeated after grouping. Totals and other reports must also be checked to ensure that suppressed cells cannot be recovered by subtraction. This threshold is a minimum control, not an absolute guarantee of anonymity.

## `monthly_sales_reporting`

Current grain: month × country × category. The existing data dictionary documents these fields; publishing each dimension remains subject to privacy checks.

| Report field | Operation / processing | Format or rule |
|---|---|---|
| `month` | Retain | Month in `YYYY-MM` format; remove the exact date. |
| `shipping_country` | Retain only if the breakdown is useful | Standardize the country; group rare countries as “Other” or suppress cells that do not meet k. |
| `product_category` | Retain only if the breakdown is useful | Normalize capitalization and whitespace; group rare categories or suppress cells that do not meet k. |
| `order_count` | Retain as an aggregated measure, if useful | Number of distinct eligible orders in the cell; assess disclosure risk in combination with other totals. |
| `distinct_customer_count` | Calculate for validation; do not publish by default | Count deduplicated people to check k ≥ 10 for each cell. The current data dictionary includes this field in the report; its publication should be confirmed, since the internal count is sufficient for the check. |
| `sales_amount_eur` | Retain as an aggregated measure | Sum of eligible sales in the cell; no amount per order or payment. |

## `country_sales_report`

Proposed grain: country, aggregated over the full publication period.

| Report field | Operation / processing | Format or rule |
|---|---|---|
| `shipping_country` | Retain after generalization | Standardized country; group as “Other” or suppress any country cell with fewer than 10 distinct people. |
| `order_count` | Retain as an aggregated measure, if useful | Number of distinct eligible orders for the published country. |
| `distinct_customer_count` | Calculate for validation; do not publish by default | Use the deduplicated count to check k ≥ 10; keep the result in the internal validation report. |
| `sales_amount_eur` | Retain as an aggregated measure | Total eligible sales for the country over the period; no transaction-level amounts. |

## `category_sales_report`

Proposed grain: product category, aggregated over the full period. Do not publish results for individual products.

| Report field | Operation / processing | Format or rule |
|---|---|---|
| `product_category` | Retain after normalization | Use the normalized category, never `product_id`, `sku`, or `product_name`; group as “Other” or suppress rare cells. |
| `order_count` | Retain as an aggregated measure, if useful | Number of distinct eligible orders represented in the category. |
| `distinct_customer_count` | Calculate for validation; do not publish by default | Check k ≥ 10 after deduplication; keep the count in the internal validation report. |
| `sales_amount_eur` | Retain as an aggregated measure | Total eligible sales for the category over the period; no exact price per item or product. |

## `category_sales_per_country`

Proposed grain: country × product category, aggregated over the full period.

| Report field | Operation / processing | Format or rule |
|---|---|---|
| `shipping_country` | Retain after normalization, if the breakdown is useful | Group rare countries as “Other” or suppress cells that do not meet the threshold after combining with the category. |
| `product_category` | Retain after normalization, if the breakdown is useful | Publish the category only, not a product identifier or name; group rare categories or suppress cells with insufficient counts. |
| `order_count` | Retain as an aggregated measure, if useful | Number of distinct eligible orders in the country × category cell. |
| `distinct_customer_count` | Calculate for validation; do not publish by default | Check k ≥ 10 for the `(shipping_country, product_category)` combination after deduplication. |
| `sales_amount_eur` | Retain as an aggregated measure | Total eligible sales in the country × category cell; no transaction-level amounts. |

## Fields Excluded from All Public Reports

Do not include the identifiers `customer_id`, `order_id`, `order_item_id`, `product_id`, or `payment_id`; exact dates; sales channels; payment details (`method`, `card_last4`); product names or references (`product_name`, `sku`); suppliers (`supplier`); or amounts and prices at the order, line-item, payment, or product level. Detailed data remains internal for calculations and checks.
