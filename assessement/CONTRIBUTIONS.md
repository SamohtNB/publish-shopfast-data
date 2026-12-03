# CONTRIBUTIONS — Group 6 · Topic 10:Publish Open Data the Right Way

| Member | Role | Main deliverable (file/folder) | Other help | Commits (approx.) |
|---|---|---|---|---|
| Thomas Masselles | Owner & Lead | the `decision` folder | creation of the gitrepository and validation of the tables | 15 commits |
| Stéphane Ho | Steward | [test_quality_privacy.py](../tests/test_quality_privacy.py), the `database` folder and the [readme.md](../readme.md) | loaded the table and selected which fields to mask when we wanted to publish some table with not treatement, and then selected the fields for the aggregated table with the data owwner when we switched on publishing aggregated tables | 20 commits |
| Justine Roecker | Custodian | [prepare_publication.py](../scripts/prepare_publication.py), [publication.py](../scripts/publication.py) and the `output` directory created by launching the first script| also helped with the anomisation of the tables and looked for inconsistency | 10 commits |
| Bradly Brun Abeng | Quality & Privacy | [quality_privacy.py](../scripts/quality_privacy.py) | creation of the tests and checked the data quality | 5 commits |

## Week log
| Date | Who | What was done | Next |
|---|---|---|---|
| 24 Nov | Thomas, Bradly, Justine, Stéphane | Repo created, roles fixed (Checkpoint 0) | establishment of project architecture and decisions regarding the perimeter, the licenses and the risks |
| 1 Dec | Thomas, Bradly, Justine, Stéphane | Checkpoint 1: scope + architecture | switching from simply masking table to creating aggregated table to still display sales while avoiging the risks of publishing PII |
| 2 Dec | Thomas, Bradly, Justine, Stéphane | Final | creation of the presentation, validation of the table and publishing on [data.gouv.fr](https://www.data.gouv.fr) |
