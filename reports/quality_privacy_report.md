# Quality & Privacy validation report — Bradly

**Snapshot:** `publish-shopfast-data.zip`, inspected 2026-12-01  
**Threshold:** k ≥ 10 distinct customers  
**Decision:** **BLOCKED — no release artifact to validate**

## Findings

| Check | Result | Evidence / reason |
|---|---|---|
| Published monthly aggregate | Not found | Source CSVs exist under `database/`, but no `monthly_sales_reporting.csv` or `public_sales.csv`. |
| Reproducible aggregation/export pipeline | Not found | No `src/`, `scripts/`, or export implementation. README asks users to place or generate files but supplies no executable workflow. |
| k≥10 and suppression | Not run | No candidate or published aggregate exists; groups tested/suppressed and minimum count are **unknown**, not zero. |
| Frictionless validation | Not run | No `datapackage.json`, schema, or published resource in the snapshot. Frictionless CLI/package also unavailable in this sandbox. |
| Approval | Conditional / proposed | Owner's perimeter/risk decision is explicitly proposed/conditional; approval evidence is not recorded. |

## Role evidence in the clone

`team-roles.yaml` assigns Thomas Masselles as data owner, Stephane Ho as steward, Justine Roecker as custodian, and Bradly Brun Abeng as quality/privacy reviewer. Thomas-attributed perimeter/licence/risk decisions exist in proposed form; catalog, dictionary, glossary and governance documentation exist. No reproducible custodian export, published aggregate, Frictionless package, or Bradly validation evidence is present. Git history includes initial repository/data structure, role declaration, README and documentation commits; it cannot establish individual completion or final approval.

## Required next steps

1. **Custodian:** agree the sales metric and distinct-person methodology; create a reproducible aggregate from approved inputs and a private candidate with one row per `month × shipping_country × category` plus `distinct_customer_count`.
2. **Steward:** add a matching Frictionless descriptor/schema and align catalog/dictionary with actual paths and definitions. Resolve the inconsistency between the claimed four authorized row-level tables and the separate aggregate-only privacy perimeter.
3. **Bradly:** from repository root run `python scripts/quality_privacy.py --input database/monthly_sales_reporting_candidate.csv --output database/monthly_sales_reporting.csv`; inspect output/report and test results. Run Frictionless only once a descriptor exists and record its actual result.
4. **Team/owner:** assess differencing/linkage, confirm rights/licence and outstanding quality issues, record final owner approval, then decide publication.

The suppression gate applies to the supplied cell counts; it cannot independently establish that they count distinct people. Do not publish totals or alternate cuts without complementary-suppression review. Do not treat a successful k gate alone as release approval.
