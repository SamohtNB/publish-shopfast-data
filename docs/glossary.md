# ShopFast — Governance & Data Glossary

| Term | Definition |
| :--- | :--- |
| **Eligible Order** | A valid, non-duplicate order dated between `2025-01-01` and `2026-11-30` that meets the agreed business criteria for inclusion (baseline: `status = delivered`, excluding `cancelled`, `pending`, `shipped`, and out-of-period records). |
| **Distinct Customer Count** | The deduplicated number of unique individuals who placed at least one eligible order within a given `(month, shipping_country, product_category)` group. Must be `>= 10` for the group to be published. |
| **Small-Count Suppression** | Privacy control that removes any aggregated row representing fewer than 10 distinct customers (`distinct_customer_count < 10`) before publication to prevent singling out individuals. |
| **Complementary Suppression** | Secondary suppression of additional cells or breakdowns when a suppressed small cell could otherwise be deduced mathematically from published subtotals or overlapping tables. |
| **Differencing Attack** | Inference risk where a reuser subtracts published partial totals from an overall total to recover the exact value of a suppressed small group. |
| **Reconciliation** | Cross-checking `orders` and `order_items` totals against `payments` (`status = captured`) to verify currency units (`EUR`), completeness, and refund handling prior to publishing metrics. |
| **Normalized Product Category** | Standardized product category label derived from `products` after trimming whitespace and unifying letter casing so equivalent categories are grouped together. |
| **Frictionless Table Schema** | Machine-readable JSON specification (`schema.json`) defining field names, data types, formats, and constraints (`required`, `minimum: 10`) validated via `frictionless validate`. |
| **DCAT (JSON-LD)** | W3C Data Catalog Vocabulary metadata file describing the dataset, temporal coverage, publisher, distribution format, and open-data licence for discovery on `data.gouv.fr`. |
| **Licence Ouverte / Open Licence 2.0** | French open-data licence published by Etalab allowing broad reuse (including commercial reuse) provided the reuser attributes the source and respects licence terms. |