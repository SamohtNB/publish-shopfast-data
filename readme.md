# ShopFast Sales Open Data — Steward Documentation

- **Dataset Status:** `Proposed` (pending final release checks, approvals, and sign-off)
- **Reporting Period:** `2025-01-01` to `2026-11-30` (out-of-period records such as `2027` are excluded)
- **Target Portal:** `data.gouv.fr`
- **Licence:** Licence Ouverte / Open Licence 2.0 (Etalab)

## Published Deliverables (Aggregated Statistics Only)

No raw row-level tables or personal/sensitive fields are published. Raw tables (`orders`, `order_items`, `products`, `payments`) remain internal, and `customers`, `support_tickets`, and `marketing_campaign_export` are completely excluded.

The open-data package covers four aggregated CSV deliverables in `output\candidates`:
1. `monthly_sales_reporting.csv` — Aggregated by `month`, `shipping_country`, and normalized `product_category` (`order_count`, `sales_amount_eur`).
2. `country_sales_report.csv` — Aggregated by `shipping_country` (`order_count`, `sales_amount_eur`).
3. `category_sales_per_country.csv` — Aggregated by `shipping_country` and normalized `product_category` (`order_count`, `sales_amount_eur`).
4. `category_sales_report.csv` — Aggregated by normalized `product_category` (`order_count`, `sales_amount_eur`).

## Preparation, Tests, Validation, and Publication

Run commands from the repository root.

1. **Prepare the aggregate candidates:**
   Run `prepare_publication.py` first:
   ```powershell
   python scripts\prepare_publication.py
   ```
   The four CSVs are written to `output\candidates\`. Private validation files are written to `output\validation\`.

2. **Run the unit test suite:**
   ```powershell
   python -m unittest discover tests -v
   ```

3. **Validate with Frictionless and complete reviews:**
   CSV candidate files are located in `output\candidates` and Table Schemas are stored in `schema`:
   ```powershell
   frictionless validate output\candidates\monthly_sales_reporting.csv --schema schema\schema_monthly_sales_reporting.json
   frictionless validate output\candidates\country_sales_report.csv --schema schema\schema_country_sales_report.json
   frictionless validate output\candidates\category_sales_per_country.csv --schema schema\schema_category_sales_per_country.json
   frictionless validate output\candidates\category_sales_report.csv --schema schema\schema_category_sales_report.json
   ```
   Review the candidate CSVs and complete the required quality, privacy, rights, metadata, and owner approvals. Do not publish until all responsible reviewers have approved the release.

4. **Publish the four CSVs (final step):**
   After all approvals are complete, run `publication.py`:
   ```powershell
   python scripts\publication.py
   ```
   Publication itself does not perform quality checks or verify approvals.

## Team Roles

- **Data Owner:** Thomas Masselles (defines publication scope; approves final publication)
- **Data Steward:** Stephane Ho (defines schema and metadata; documents reuse terms)
- **Data Custodian:** Justine Roecker (prepares reproducible export; maintains versions and execution logs)
- **Quality & Privacy Reviewer:** Bradly Brun Abeng (verifies `k >= 10` and suppression rules; produces validation report)