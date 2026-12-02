# Decision 01 — Publication perimeter

- **Decision owner:** Thomas Masselles, data owner
- **Draft date:** 2026-12-01
- **Status:** Proposed; current release gate is **2026-12-02** pending the checks and approvals below

## Decision

We propose publishing four aggregated CSV reports on data.gouv.fr for **2025-01-01 through 2026-11-30**:

| Candidate file | Grain | Public fields |
|---|---|---|
| `monthly_sales_reporting.csv` | Month × shipping country × normalized product category | `month`, `shipping_country`, `product_category`, `order_count`, `sales_amount_eur` |
| `country_sales_report.csv` | Shipping country over the full period | `shipping_country`, `order_count`, `sales_amount_eur` |
| `category_sales_report.csv` | Normalized product category over the full period | `product_category`, `order_count`, `sales_amount_eur` |
| `category_sales_per_country.csv` | Shipping country × normalized product category over the full period | `shipping_country`, `product_category`, `order_count`, `sales_amount_eur` |

These are candidate deliverables in `output/candidates`, not approved or published resources. Do not publish any row-level source data. The private distinct-person counts used for the minimum-group check are not public report fields.

## Sources, scope, and metric rules

The candidate preparation uses `orders`, `order_items`, and `products`; `customers` is accessed internally only to derive distinct-person counts for privacy validation. `customers`, `support_tickets`, and `marketing_campaign_export` are excluded from publication. `payments` is not currently used by the preparation script and must not be treated as reconciled evidence until its units, refund handling, and relationship to order and line-item amounts are verified.

The candidate pipeline includes orders marked delivered (after trimming and case normalization), with a unique non-empty order ID, a known customer reference, a valid date in the reporting period, and a positive, parseable order total. It aggregates only associated lines with a positive quantity, a non-negative parseable EUR unit price, and a product mapped to a normalized category. `order_count` is the number of distinct eligible orders represented in each group. The candidate `sales_amount_eur` is calculated as the sum of quantity × unit price for those lines. This is the current pipeline calculation, not yet a validated net-sales or payment-reconciled measure; refunds, canceled orders, incomplete lines, and the relationship to order totals must be resolved and documented before release.

The period is represented as `YYYY-MM` in the monthly report; no exact dates are published. Country values are standardized shipping-country codes and categories are normalized. The internal candidate/validation files may use `category` as an alias; any public export must use the agreed `product_category` field.

## Privacy and exclusions

Every cell in every report must represent at least **10 deduplicated distinct people**, assessed at that report's full grain. Counts must be calculated privately and verified across the complete population, including suppressed cells. The current person-matching method and its fallback behavior must be reviewed to ensure that it neither merges different people nor counts the same person multiple times. Suppress groups below the threshold, and test all four reports together for recovery by subtraction or overlapping totals. Grouping rare values as “Other” does not remove the need to repeat these checks.

Do not publish direct or indirect row-level identifiers, names, email addresses, phone numbers, addresses, exact dates, customer/order/payment/ticket identifiers, card details, product IDs, SKUs, product names, supplier fields, or free text. Do not publish `distinct_customer_count` by default; it is a private validation measure, not necessary public metadata. No detailed breakdown is approved unless it passes the controls in [03-risks.md](./03-risks.md).

## Rationale and release conditions

These four aggregates are intended to support analysis of sales trends without exposing individual transactions. Their presence as candidate CSVs does not show that they are safe or ready to publish. The quality/privacy report currently records **2026-12-02**: `output/published` is missing and the complete private `output/validation/cell_counts.csv` needed for k and differencing review is unavailable. The candidates must not be presented as published or approved data.

Release requires validated sales and eligibility rules, a reproducible export with the four agreed schemas, complete quality and privacy validation with no unresolved findings, confirmed publication rights, and recorded owner and required approver sign-off. The data owner reports that the CDO, CFO, and data owner approved the proposal, but the evidence, date, and scope are not recorded here; attach or reference it before release. GDPR does not itself require this publication; the responsible organization must confirm the applicable publication authority and legal basis.

## Review

Reassess this perimeter if the period, sources, metric rules, report grains, or intended uses change. The data owner approves publication; the steward and custodian provide the schema, source-rule documentation, and reproducible export; the quality and privacy reviewer records the validation evidence.
