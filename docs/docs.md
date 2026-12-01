# ShopFast — Publication & Methodology Documentation

## 1. Purpose & Scope
This document explains how ShopFast's open-data sales statistics (`monthly_sales_reporting`) are produced, validated, and licensed for reuse on `data.gouv.fr`.

- **Reporting Window:** `2025-01-01` through `2026-11-30` (monthly aggregation).
- **Intended Reusers:** Researchers, journalists, public bodies, and analysts studying macro sales trends.
- **Granularity:** Aggregated groups by `month`, `shipping_country`, and normalized `product_category` (no row-level transaction or customer records).

## 2. Authoritative Sources & Calculation Rules
Metrics are computed strictly from approved internal tables:
1. **Orders (`orders`):** Only complete, valid orders within `2025-01-01`..`2026-11-30` are retained. Duplicate `order_id` records, missing/invalid dates, and dates in `2027` are excluded and logged. Under the current baseline rule, only `status = delivered` orders count as eligible orders (`cancelled`, `pending`, and `shipped` are excluded).
2. **Order Lines & Products (`order_items`, `products`):** Line items are joined to eligible orders after checking referential integrity (`order_id`, `product_id`) and valid prices/quantities. Product categories are normalized (whitespace trimmed, consistent casing).
3. **Payments (`payments`):** Used solely for upstream reconciliation (verifying captured payment amounts against order totals and identifying refunded orders) once unit consistency is confirmed. Payment details are never exported.
4. **Customer Deduplication:** `distinct_customer_count` counts unique individuals per group rather than raw order count or unverified duplicate accounts.

*(Note: Any adjustments to eligible-order status or refund deduction rules agreed by the Data Owner before final release must be reflected here and in `dictionary.md`.)*

## 3. Privacy, Anonymization & Residual Risk Controls
- **No Row-Level Data:** Customer, order, payment, ticket, and marketing campaign records are excluded.
- **Minimum Group Size ($k \ge 10$):** Every published row represents at least **10 distinct customers**. Groups with fewer than 10 distinct customers are suppressed before export.
- **Inference & Differencing Protection:** Published totals and breakdowns are checked so suppressed small cells cannot be reconstructed by subtraction or cross-dimension differencing (complementary suppression or dimension removal is applied if needed).
- **Limitations for Reusers:** Because groups with `< 10` distinct customers are omitted, summing published rows may underestimate true company-wide totals in low-volume countries or categories.

## 4. Quality & Schema Validation
Before publication, the exported CSV must pass:
1. **Schema Validation:** `frictionless validate <export.csv> --schema schema.json` passes with zero errors.
2. **Privacy & Quality Report:** Verification that `distinct_customer_count >= 10` on every row, zero prohibited fields are present, and all data-quality exclusions are documented.

## 5. Licence & Attribution
- **Licence:** Proposed under **Licence Ouverte / Open Licence 2.0 (Etalab)** (`https://www.etalab.gouv.fr/licence-ouverte-open-licence/`), permitting commercial and non-commercial reuse subject to attribution.
- **Attribution Requirement:** Reusers must credit **ShopFast** as the source, cite the dataset title and period (`2025-01-01` to `2026-11-30`), and link to the Licence Ouverte 2.0 text.
- **Release Gate:** Publication remains `Proposed` until Data Owner/CDO/CFO approvals, publication rights checks, and final privacy sign-off are recorded.