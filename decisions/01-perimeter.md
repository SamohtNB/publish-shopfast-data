# Decision 01 — Publication perimeter

- **Decision owner:** Thomas Masselles, data owner
- **Draft date:** 2026-12-01
- **Status:** Proposed; publication is conditional on the checks and approvals below

## Decision

We propose publishing aggregated ShopFast sales statistics on data.gouv.fr for the period **2025-01-01 through 2026-11-30**. No customer-, order-, payment-, or ticket-level records will be published.

## Purpose and intended reuse

The purpose is to provide transparent, reusable information about ShopFast sales activity and trends. Potential reusers include researchers, journalists, public bodies, and analysts. The published data should be useful for analysis without exposing information about individual customers or transactions.

## Source data and scope

Candidate source tables are `orders`, `order_items`, and `products`. The data steward must select and document the authoritative source and calculation for each metric before export. `payments` may be used for reconciliation only after its amounts and relationship to order totals have been verified.

The proposed reporting period is monthly. Candidate dimensions are month, shipping country, and normalized product category, subject to data-quality review and the minimum-group rule below. Candidate measures are order count, distinct-customer count, and sales amount in EUR. The definitions of an eligible order, cancellations, refunds, and sales amount must be agreed and documented before publication.

Only complete, valid records in the reporting period may contribute. Records with missing or invalid dates, dates outside the period, duplicate order identifiers, unresolved customer/product references, or invalid amounts must be investigated and handled according to documented rules. In particular, dates in 2027 must not be included in this reporting period.

## Privacy and exclusions

Do not publish direct identifiers or row-level data, including names, email addresses, phone numbers, addresses, customer/order/payment/ticket identifiers, card details, or free-text fields. Exclude the `customers`, `support_tickets`, and `marketing_campaign_export` tables from the publication export. Do not publish detailed product or geographic breakdowns unless they pass the group-size and inference-risk checks in [03-risks.md](./03-risks.md).

Every published group must represent at least **10 distinct customers**. The steward must use a deduplicated person count, not merely a count of customer IDs or orders. Suppress groups below the threshold and assess whether totals or other published cells could reveal their values.

## Rationale and conditions

Aggregated monthly statistics can support analysis of sales trends while reducing exposure compared with transaction-level data. This is a proposed scope, not a finding that the data is already anonymous or ready to publish. The release depends on validated metric definitions, successful quality and privacy checks, confirmation of publication rights, and recorded approval.

The data owner reports that the CDO, CFO, and data owner approved the proposal. Their approval evidence, date, and scope are not recorded here; attach or reference them before release. The status remains proposed until the release conditions are met. GDPR does not itself require this publication. The legal basis and applicable publication authority must be confirmed by the responsible organization.

## Review

Reassess the perimeter if the reporting period, source tables, metrics, breakdowns, or intended uses change. The data owner approves the publication decision; the steward and custodian provide the schema, validation evidence, and reproducible export.
