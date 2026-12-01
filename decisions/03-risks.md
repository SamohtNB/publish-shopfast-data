# Decision 03 — Publication risks and controls

- **Decision owner:** Thomas Masselles, data owner
- **Draft date:** 2026-12-01
- **Status:** Proposed; release only after controls are tested and approved

## Risk assessment

| Risk | Why it matters here | Proposed control and release evidence |
|---|---|---|
| Identification or singling out from a small group | Detailed monthly, country, or category breakdowns may describe very few customers. | Require at least 10 distinct customers in every published group. Deduplicate people rather than counting customer IDs. Suppress smaller groups; record the distinct-customer count used for each cell in a private validation report. |
| Inferring suppressed values | A suppressed cell may be calculated from a published total or overlapping breakdowns. | Test totals, subtotals, and overlapping dimensions for differencing. Apply complementary suppression or remove the relevant breakdowns where a suppressed value could be derived. |
| Linkage with other public information | Exact periods or detailed categories may allow a reuser to connect sales figures with information about a known person or event. | Publish monthly rather than transaction dates. Use only necessary, sufficiently broad dimensions; review the combined release and likely public data sources before publication. |
| Accidental disclosure from source fields | Customer and payment records include identifiers; support-ticket text can contain contact, financial, and other sensitive details. | Export only approved aggregate fields. Exclude customer, payment-detail, marketing-campaign, and support-ticket records, including all free text and identifiers. Inspect the final export for unexpected columns and values. |
| Incorrect or misleading statistics | The inventory records duplicate order IDs, missing and out-of-period dates, invalid amounts, status variants, unresolved references, and uncertain payment amount units. | Define the sales measure and eligible-order rules; normalize statuses and categories; investigate duplicates, invalid dates and amounts, and unresolved references. Reconcile payment amounts before using them. Document exclusions and validate the exported data. |
| Rights or licence conflict | Source contracts or third-party rights may limit publication; open licensing permits broad reuse. | Confirm authority to publish each included source and compatibility with the proposed licence. Do not include data with unresolved rights. |
| Release is copied and difficult to retract | Open data may be downloaded, mirrored, and reused after publication. | Treat publication as effectively persistent. Complete owner, legal/privacy, quality, and licence checks before release; retain a versioned export and validation report. |

## Required release checks

Do not publish until all of the following are true:

1. The source tables, reporting period, metric definitions, and exclusions match [01-perimeter.md](./01-perimeter.md).
2. The export contains only approved aggregate fields and no row-level identifiers or free text.
3. Every published group has at least 10 distinct customers; suppressed values cannot be recovered from published totals or overlapping groups.
4. Data-quality issues affecting the published metrics have documented resolutions or exclusions.
5. The reproducible export passes the project's Frictionless validation, and the privacy check is recorded in a validation report.
6. Publication rights, licence metadata, and the required approvals are documented.

## Residual risk and review

The threshold of 10 is a minimum control, not a guarantee of anonymity. Aggregates can still create disclosure risk through linkage, inference, or combination with other releases. The data owner and privacy reviewer must assess the final table as a whole and reduce its detail further if needed. Reassess the risks before each refresh and whenever a new breakdown or dataset is added.