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

## Tests

Run the unit test suite from the repository root (`C:\Users\steph\Documents\GitHub\publish-shopfast-data`):

```powershell
python -m unittest discover tests -v
```

Sample passing test output:

```text
PS C:\Users\steph\Documents\GitHub\publish-shopfast-data> python -m unittest discover tests -v
test_clean_fixture_passes (test_quality_privacy.CheckerTests.test_clean_fixture_passes) ... ok
test_exactly_one_suppressed_child_is_recoverable (test_quality_privacy.CheckerTests.test_exactly_one_suppressed_child_is_recoverable) ... ok
test_extra_file_fails_closed (test_quality_privacy.CheckerTests.test_extra_file_fails_closed) ... ok
test_forbidden_column_fails (test_quality_privacy.CheckerTests.test_forbidden_column_fails) ... ok
test_invalid_month_negative_metric_duplicate_and_missing_private_count (test_quality_privacy.CheckerTests.test_invalid_month_negative_metric_duplicate_and_missing_private_count) ... ok
test_k_below_ten_fails (test_quality_privacy.CheckerTests.test_k_below_ten_fails) ... ok
test_two_complementarily_suppressed_children_do_not_trigger_exact_one_rule (test_quality_privacy.CheckerTests.test_two_complementarily_suppressed_children_do_not_trigger_exact_one_rule) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.214s

OK
```

## Preparation, Validation, and Publication

Run commands from the repository root in the following order:

1. **Prepare the aggregate candidates** (you must run `prepare_publication.py` first):
   ```powershell
   python scripts\prepare_publication.py
   ```
   The four CSVs are written to `output\candidates\`. Private validation files are written to `output\validation\`.

2. **Validate the schemas (Frictionless)** and review the candidate CSVs to complete the required quality, privacy, rights, metadata, and owner approvals. Do not publish until all responsible reviewers have approved the release.

3. **Publish the release** (after all approvals are complete, run `publication.py` to publish the four CSVs):
   ```powershell
   python scripts\publication.py
   ```
   > **Note:** `publication.py` itself does not perform quality checks or verify approvals.

## Frictionless Validation

CSV candidate files are located in `output\candidates` and Table Schemas are stored in `schema`:

```powershell
frictionless validate output\candidates\monthly_sales_reporting.csv --schema schema\schema_monthly_sales_reporting.json
frictionless validate output\candidates\country_sales_report.csv --schema schema\schema_country_sales_report.json
frictionless validate output\candidates\category_sales_per_country.csv --schema schema\schema_category_sales_per_country.json
frictionless validate output\candidates\category_sales_report.csv --schema schema\schema_category_sales_report.json
```

## Team Roles

- **Data Owner:** Thomas Masselles (defines publication scope; approves final publication)
- **Data Steward:** Stephane Ho (defines schema and metadata; documents reuse terms)
- **Data Custodian:** Justine Roecker (prepares reproducible export; maintains versions and execution logs)
- **Quality & Privacy Reviewer:** Bradly Brun Abeng (verifies $k \ge 10$ and suppression rules; produces validation report)