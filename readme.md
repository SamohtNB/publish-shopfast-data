# ShopFast — Monthly Sales Statistics (Open Data)

Aggregated monthly sales statistics for **ShopFast** covering **2025-01-01 through 2026-11-30**, prepared for open publication on **data.gouv.fr** under the **Licence Ouverte / Open Licence 2.0 (Etalab)**.

> **Note:** This dataset contains **only aggregated monthly statistics** (`monthly_sales_reporting`). No customer-, order-, payment-, or support-ticket-level records are published.

---

## 1. Overview & Purpose

- **Publisher / Source:** ShopFast (`publish-shopfast-data`)
- **Temporal Coverage:** `2025-01-01` to `2026-11-30` (monthly reporting, `YYYY-MM`)
- **Granularity:** Aggregated by `month`, `shipping_country`, and normalized `product_category`
- **Intended Reuse:** Analysis of macro sales trends, seasonal patterns, and category/country performance by researchers, journalists, public bodies, and analysts.
- **Publication Status:** `Proposed` (release conditional on recorded CDO, CFO, and Data Owner approval, rights confirmation, Frictionless schema validation, and privacy sign-off).

---

## 2. Repository Documentation Structure

- `README.md` — Re-user guide (scope, metrics, privacy rules, licence, and quickstart)
- `schema.json` — Frictionless Table Schema for automated validation (`frictionless validate`)
- `dcat.jsonld` — DCAT (JSON-LD) catalog metadata for `data.gouv.fr`
- `catalog.md` — Inventory of the published dataset and non-published internal sources
- `dictionary.md` — Field-level definitions, types, formats, units, and constraints
- `docs.md` — Detailed methodology, source lineage, and release checks
- `glossary.md` — Governance, data-quality, and privacy terminology

---

## 3. Data Schema (`monthly_sales_reporting.csv`)

Every row in the exported CSV conforms to `schema.json`:

| Column | Type | Format / Unit | Required | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `month` | `string` | `YYYY-MM` | Yes | `^\d{4}-\d{2}$` (`2025-01`..`2026-11`) | Calendar month of eligible orders. |
| `shipping_country` | `string` | Normalized text | Yes | Non-empty | Standardized shipping country of the order. |
| `product_category` | `string` | Normalized text | Yes | Non-empty | Standardized product category (trimmed whitespace, unified casing). |
| `order_count` | `integer` | Count | Yes | `>= 1` | Count of distinct, valid, eligible orders in the group. |
| `distinct_customer_count` | `integer` | Count | Yes | `>= 10` | Deduplicated count of distinct customers in the group. |
| `sales_amount_eur` | `number` | `EUR` | Yes | Valid numeric amount | Aggregated sales amount in euros for the group. |

---

## 4. Methodology & Calculation Rules

The published statistics are derived reproducibly from approved internal source tables (`orders`, `order_items`, `products`, and `payments` for upstream reconciliation only):

1. **Eligible Orders:** Only valid, non-duplicate orders dated between `2025-01-01` and `2026-11-30` with `status = delivered` are counted. Orders with `canceled` or other non-delivered statuses, duplicate `order_id` entries, unresolved references, and out-of-period dates (including `2027` or missing/invalid dates) are excluded.
2. **Line Items & Categories:** `order_items` are joined to eligible orders after checking referential integrity (`order_id`, `product_id`) and valid quantities/prices. Product categories from `products` are normalized (whitespace trimmed, consistent casing).
3. **Cancellations, Refunds & Payment Reconciliation:** Cancellation (`canceled`) and refund statuses/records may appear across separate files or tables; `payments` is used only after verifying amounts, units (`EUR`), and alignment with order totals, following agreed rules for cancellations and refunds.
4. **Customer Deduplication:** `distinct_customer_count` counts unique deduplicated individuals per group rather than raw order count or customer ID count.

---

## 5. Privacy, Anonymization & Interpretation Limits

- **No Personal Data or Row-Level Records:** Direct identifiers (`customer_id`, `order_id`, `payment_id`, `ticket_id`, names, emails, addresses), sensitive commercial fields (`sku`, `supplier`, payment `method`, `card_last4`), and prohibited tables (`customers`, `support_tickets`, `marketing_campaign_export`) are completely excluded.
- **Minimum Group Size ($k \ge 10$):** Every published group represents **at least 10 distinct customers**. Any `(month, shipping_country, product_category)` cell with fewer than 10 distinct customers is suppressed prior to release.
- **Inference Protection:** Published breakdowns are checked against differencing attacks so suppressed small cells cannot be reconstructed from totals or overlapping tables.
- **Residual Risk & Analytical Limitation:** A threshold of 10 distinct customers is a minimum control rather than an absolute guarantee of anonymity; the table is reviewed overall and reassessed before refreshes. Because small groups are suppressed, summing published rows may underestimate total activity in low-volume countries, months, or categories.

---

## 6. Licence & Attribution

This dataset is proposed for publication under the **Licence Ouverte / Open Licence 2.0 (Etalab)**:
- **Official Licence Text:** https://www.etalab.gouv.fr/licence-ouverte-open-licence/
- **Permitted Reuse:** Free to copy, distribute, adapt, and reuse for commercial and non-commercial purposes, subject to proper attribution.
- **Required Attribution:** Re-users must credit **ShopFast** as the data source, cite the dataset title (*ShopFast Monthly Sales Statistics*) and reporting period (`2025-01-01` to `2026-11-30`), and include a link to the Licence Ouverte 2.0.

---

## 7. Quickstart: Validation & Usage

### Validate against `schema.json` (CLI)

```bash
pip install frictionless
frictionless validate data/monthly_sales_reporting.csv --schema schema.json