# ShopFast — Governance & Data Glossary

| Term | Definition |
| :--- | :--- |
| **Eligible Order** | A valid, non-duplicate order dated between `2025-01-01` and `2026-11-30` with `status = delivered` (excluding `canceled`, non-delivered statuses, out-of-period dates such as `2027`, invalid amounts, and unresolved references). |
| **Cancellation (`canceled`)** | Status indicating a cancelled order or non-completed transaction; cancellation records or statuses may appear in distinct source tables/files and are excluded or accounted for per documented rules rather than counted as delivered sales. |
| **Refund** | Reversal or partial/full return of a payment or order amount; refund indicators/amounts may appear in a separate file or table (such as `payments` or refund records) and must be reconciled and handled according to agreed rules. |
| **Distinct Customer Count** | The deduplicated number of unique individuals who placed at least one eligible order within a given `(month, shipping_country, product_category)` group. Must be `>= 10` for the group to be published. |
| **Small-Count Suppression** | Privacy control that removes any aggregated row representing fewer than 10 distinct customers (`distinct_customer_count < 10`) before publication to prevent singling out individuals. |
| **Complementary Suppression** | Secondary suppression of additional cells or breakdowns when a suppressed small cell could otherwise be deduced mathematically from published subtotals or overlapping tables. |
| **Differencing Attack** | Inference risk where a reuser subtracts published partial totals from an overall total to recover the exact value of a suppressed small group. |
| **Reconciliation** | Cross-checking `orders` and `order_items` totals against `payments` (including refund/status checks across files) to verify currency units (`EUR`), completeness, and order-total alignment prior to release. |
| **Normalized Product Category** | Standardized product category label derived from `products` after trimming whitespace and unifying letter casing so equivalent categories are grouped together. |
| **Frictionless Table Schema** | Machine-readable JSON specification (`schema.json`) defining field names, data types, formats, and constraints (`required`, `minimum: 10`) validated via `frictionless validate`. |
| **DCAT (JSON-LD)** | W3C Data Catalog Vocabulary metadata file describing the dataset, temporal coverage, publisher, distribution format, and open-data licence for discovery on `data.gouv.fr`. |
| **Licence Ouverte / Open Licence 2.0** | French open-data licence published by Etalab allowing broad reuse (including commercial reuse) provided the reuser attributes the source and respects licence terms. |