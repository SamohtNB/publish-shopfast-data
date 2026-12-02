# Decision 03 — Publication risks and controls

- **Decision owner:** Thomas Masselles, data owner
- **Draft date:** 2026-12-01
- **Status:** Proposed; current release gate is **2026-12-02**

## Risk assessment

| Risk | Why it matters for these reports | Required control and release evidence |
|---|---|---|
| Identification or singling out from a small group | The monthly report combines month, shipping country, and category; the other reports expose country, category, or country × category totals. A cell can represent few people even when its order count or sales value is large. | Require at least 10 deduplicated distinct people in every published cell at its full report grain. Use a private, complete count file that includes published and suppressed cells. Validate the person-deduplication method, including its fallback cases; record results without exposing counts publicly. |
| Re-identification by combining reports | A value suppressed in one report may be derived from country, category, or monthly totals in another report. | Review the four reports as one release. Test parent totals and overlapping dimensions for differencing; use complementary suppression or remove affected breakdowns. Do not rely on testing each CSV in isolation. |
| Disclosure through candidate and validation artifacts | Candidate CSVs sit separately from the publication directory, and private suppression/cell-count files contain information that must not be released. The current public monthly candidate has no distinct-person count, which is correct for public output but means k cannot be validated from that file alone. | Keep validation artifacts private. Confirm the release directory contains exactly the four approved CSVs and that the private validation file covers every candidate cell, all report dimensions, and suppressed as well as retained cells. Check filenames, headers, and metadata before upload. |
| Incorrect or misleading sales figures | The current preparation selects delivered orders and calculates sales from quantity × unit price in valid order lines. It does not currently use payments for reconciliation, and refunds, order totals, and payment amount units need documented treatment. | Validate eligible-order, line-item, cancellation, refund, and sales rules against source data. Reconcile or explicitly justify the line-item measure; investigate duplicates, missing/invalid dates and amounts, unresolved references, invalid quantities/prices, and status variants. Record exclusions and reproduce the aggregates. |
| Incorrect minimum-group counts | `customers` is used internally to deduplicate people. Matching by normalized email, with name or customer-ID fallbacks, can over- or under-count people if identities are incomplete or ambiguous. | Have the quality/privacy reviewer validate the matching approach and fallback behavior. Do not infer k from `order_count`, or from the public files; compute it privately for every report cell and recheck after any grouping or suppression. |
| Linkage with other public information | Monthly timing, destination country, or category may make sales events easier to associate with known people or events. | Publish month rather than exact dates. Retain only useful, sufficiently broad dimensions; review the combined release and likely external information sources. Generalize or remove dimensions if the residual risk is not acceptable. |
| Accidental source-field disclosure | Customer and payment data include identifiers; support-ticket text can contain contact, financial, and other sensitive details. | Publish only the allowlisted aggregate fields in [01-perimeter.md](./01-perimeter.md). Exclude raw/customer/payment details, source identifiers, product-level data, and all free text. Inspect the final files and metadata for unexpected columns or values. |
| Rights or licence conflict | Open licensing permits broad reuse, while source contracts or third-party rights may limit publication. | Confirm authority and licence compatibility for each included source and measure. Keep payments out unless their terms and use are verified. Resolve rights before release. |
| Release is copied and difficult to retract | Open data may be downloaded, mirrored, and reused after publication. | Treat release as effectively persistent. Complete owner, rights, quality, privacy, and licence checks before upload; retain a versioned export and validation evidence. |

## Current release gate

The quality/privacy report records **2026-12-02**. It reports no `output/published` directory and no private `output/validation/cell_counts.csv`; therefore, the four candidate CSVs have not been verified as a complete publication and k/differencing checks cannot be relied on. The report's passing checks do not override these failures. Keep all candidates unpublished until a complete rerun records GO and the remaining legal, rights, and owner approvals are complete. See [the quality/privacy report](../reports/quality_privacy_report.md).

## Required release checks

Do not publish until all of the following are true:

1. The four filenames, report grains, period, public fields, and source exclusions match [01-perimeter.md](./01-perimeter.md) and [04-aggregation.md](./04-aggregation.md).
2. Sales, eligible-order, line-item, refund, and reconciliation rules are validated and documented; the export is reproducible.
3. The publication directory contains exactly the four approved aggregate CSVs. Their public schemas use `product_category` consistently and contain no private distinct-person counts, row-level identifiers, or free text.
4. A private full-cell validation file covers all four reports, with dimensions matching each report's grain and counts for retained and suppressed cells. Every retained cell has at least 10 validated distinct people.
5. Cross-report and within-report differencing checks show that suppressed values cannot be recovered; any failure is resolved by complementary suppression or removing dimensions.
6. Quality/schema checks and a final privacy review pass, with evidence recorded. The automated quality/privacy gate must report GO.
7. Publication rights, Licence Ouverte attribution metadata, and required approvals are documented.

## Residual risk and review

The threshold of 10 is a minimum control, not a guarantee of anonymity. Aggregates may still create disclosure risk through linkage, inference, or combination with other releases. The data owner and privacy reviewer must assess the final four-table release as a whole and reduce its detail further if needed. Reassess before each refresh and whenever a report, dimension, or source changes.
