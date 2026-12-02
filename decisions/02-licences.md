# Decision 02 — Open-data licence

- **Decision owner:** Thomas Masselles, data owner
- **Draft date:** 2026-12-01
- **Status:** Proposed; confirm publication rights before release

## Decision

We propose publishing only the four aggregated candidate reports defined in [01-perimeter.md](./01-perimeter.md) under the **Licence Ouverte / Open Licence 2.0 (Etalab)**, subject to confirmation that ShopFast has the rights and authority to publish them and that the final files contain no personal data.

The proposed resources are `monthly_sales_reporting.csv`, `country_sales_report.csv`, `category_sales_report.csv`, and `category_sales_per_country.csv`. This licence decision does not apply to the internal source tables, private validation files, or suppressed-cell details. No candidate file is authorized for release while the current quality/privacy gate remains 2026-12-02.

Official licence information: [Licence Ouverte / Open Licence 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).

## Why this licence

The Licence Ouverte is a French open-data licence that enables broad reuse, including commercial and non-commercial reuse, subject to its terms. It supports the objective of making the approved aggregate statistics discoverable and reusable.

## Reuse conditions and attribution

For each released CSV, the dataset metadata, README, and data.gouv.fr listing must consistently name the publisher and source, identify the licence and link to its official text, and provide the required attribution information. Reusers must comply with the licence's attribution and other applicable terms.

## Rights and limitations

Before release, confirm ShopFast's authority to publish the statistics derived from `orders`, `order_items`, and `products`, including any relevant supplier or third-party rights. The current preparation calculates candidate sales from eligible order lines; payment data is not currently used by that preparation. If payments are later used to reconcile or amend the measure, confirm the applicable payment-provider terms and document the method before publication. Do not include any source information with unresolved rights.

Although `customers` is used internally to calculate distinct-person counts for privacy checks, it is not part of the licensed publication. No customer data, payment details, source identifiers, or suppressed-cell validation data may be bundled with the public reports.

An open-data licence does **not** create a lawful basis to disclose personal data, make data anonymous, or remove confidentiality and privacy obligations. The group-size, suppression, and cross-report differencing controls in [03-risks.md](./03-risks.md) remain required.

Because this is an open licence, the publisher must not promise to prohibit commercial reuse or other reuse that the licence permits. If ShopFast requires such restrictions, reconsider this proposed licence and the open-data objective before publication.

## Approval condition

Record who confirmed publication rights, which sources and terms were reviewed, and when. Do not mark the licence decision approved until the rights check, final privacy review, quality/privacy GO decision, and required publication approvals are documented.
