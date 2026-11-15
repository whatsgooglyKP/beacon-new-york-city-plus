# Analysis-output validation

Prepared 11/2026 for the New York City edition. These checks document the
rerun audited analysis (2,327 five-borough tracts). See TEST_RESULTS.md for
the automated suite.

- PASS: 2,327 unique 11-digit tract keys, matching ACS and TIGER 2024 for the five boroughs
- PASS: County allowlist and counts (Bronx 361, Brooklyn 805, Manhattan 310, Queens 725, Staten Island 126)
- PASS: Wide/curated/mapping/DQ key agreement with the geography spine
- PASS: Clean primary rates stay in 0–100
- PASS: LILA flags are binary
- PASS: LILA counts: 7 straight-line, 37 driving-distance
- PASS: Poverty Q75 is 23.2%; default high-poverty + SD LILA shortlist has 2 tracts
- PASS: All 2,327 tracts have an official NYC NTA assignment (High confidence)
- PASS: Core rates match original ACS rows for the NYC allowlist
- PASS: No flagged cell with a numeric sentinel remains exact in wide output
- PASS: 7,884 retailer points remain separate address records
- PASS: No NYC reliable-transportation rate fabricated
- PASS: All joined source fields in column dictionary
- PASS: Cell-level flags auditable
- PASS: Unrelated business indicators excluded from curated screening fields
- PASS: CSV and parquet numerics agree
- PASS: SNAP-gap model: 2,231 modeled, 96 excluded; OOF MAE 6.90 vs 12.89 baseline; R² 0.679; 15 likely under-enrolled flags

The reusable pipeline is implemented and verified; see README.md and TEST_RESULTS.md. Statistical rankings and geographic labels still require local review.
