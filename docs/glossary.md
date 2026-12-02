# Glossary — ShopFast Sales Open Data

- **Aggregated Statistics:** Summary metrics (`order_count`, `sales_amount_eur`, `distinct_customer_count`) computed over grouped dimensions without exposing individual rows, users, orders, or payments.
- **Differencing Attack:** Inferring sensitive or small-group values by comparing overlapping or complementary aggregates (for example, comparing a country total against a country-by-category breakdown or a monthly series).
- **Distinct Customer Count (`distinct_customer_count`):** Number of unique, deduplicated customers contributing to a given aggregate cell.
- **Minimum Group Threshold (`k >= 10`):** Privacy rule requiring at least 10 deduplicated distinct customers per published group; smaller groups are suppressed. It is a minimum control rather than a full guarantee against re-identification or inference.
- **Normalized Product Category (`product_category`):** Standardized category label (such as `Beauty`, `Books`, `Electronics`, `Fashion`, `Home`, `Sports`) mapped from internal product records.
- **Proposed Status:** Pre-publication state indicating the dataset specification and draft package are under review and not yet approved for release until all checks and sign-offs are recorded.
- **Suppression:** Removal or omission of aggregate cells that fall below the minimum customer threshold or pose differencing/inference risk.