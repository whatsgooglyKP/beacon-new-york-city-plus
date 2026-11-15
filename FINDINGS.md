# New York City food-access data findings

Prepared 11/2026 for the BEACON NYC edition (`beacon-new-york-city-plus`).
Seeded from the Central Florida BEACON-FAAB.v3 methodology; that original
repository was left unchanged. Counts below were measured from the DataKind
source snapshots and the rerun pipeline. None are invented.

## Scope
The five ACS 5-year 2024 archives contain 3,085 actual tract records across the
three DataKind target regions (Central Florida, New York City, and Salt Lake
County), plus a descriptive header row. This edition keeps **only New York City’s
five boroughs**:

| Borough (county) | FIPS | ACS / TIGER tracts |
|---|---|---:|
| Bronx (Bronx) | 36005 | 361 |
| Brooklyn (Kings) | 36047 | 805 |
| Manhattan (New York) | 36061 | 310 |
| Queens (Queens) | 36081 | 725 |
| Staten Island (Richmond) | 36085 | 126 |
| **Total** | | **2,327** |

The TIGER/Line 2024 New York tract file, restricted to those five county FIPS
codes, has the same 2,327 GEOIDs as ACS. The official NYC DCP 2020 tract-to-NTA
crosswalk also has 2,327 rows. All 2,327 tracts received a High-confidence official
NTA assignment (262 unique NTAs).

USDA SRAM tables are nationwide (84,119 rows). After the NYC filter, SRAM 2020
tract identifiers cover 2,324 of the 2,327 ACS/TIGER tracts. The three ACS-only
tracts are retained on the spine with missing SRAM fields; they are not dropped
and not invented. The mortgage workbook’s NYC five-borough rows number 2,163;
absent tracts are unknown, not zero loans. The NY CRA PDF yielded 2,274 unique
NYC tract records, all inside the ACS spine; non-borough counties in the same
metro report were skipped. 7,884 SNAP-authorized retailer points fall in the five
borough counties.

## Screening (poverty + LILA)
Poverty-rate Q75 among core tracts is **23.2%**. USDA straight-line LILA
(0.5 urban / 10 rural miles) flags **7** tracts; driving-distance LILA flags
**37**. The default high-poverty + straight-line LILA shortlist has **2**
candidates: Randall’s Island (Manhattan) and Hunts Point (Bronx). That sparsity
is a real feature of dense NYC retail geography, not a pipeline error. LILA here
measures access to SNAP-authorized stores, not supermarket-only access.

## SNAP enrollment-gap model
Standardized ridge regression, five-fold out-of-fold predictions, six allowlisted
non-SNAP predictors. 2,231 tracts modeled; 96 excluded (missing SNAP rate or
non-household tracts).

| Metric | Ridge OOF | Naive mean OOF |
|---|---:|---:|
| MAE (percentage points) | 6.9045 | 12.8919 |
| R² (pooled OOF) | 0.6794 | −0.0000 |

The documented uncertainty rule flags **15 of 2,327** tracts as likely
under-enrolled. This is a model-relative outreach hypothesis, not proof of
eligibility or unmet food need. A recognizable example is East Harlem (North),
GEOID `36061017800`: actual SNAP 13.3% ± 6.1 pp versus expected 32.9%.

Other flagged NTAs include Flushing–Willets Point (three tracts), Harlem (North)
(two tracts), East Flushing, Queensboro Hill, Murray Hill–Broadway Flushing,
Pelham Bay–Country Club–City Island, Midwood, Co-op City, Ozone Park,
Springfield Gardens (North)–Rochdale Village, and Kew Gardens.

See `MODEL_CARD.md` for the flag rule, caveats, and feature list.

## Outputs
- `output/tract_clean.*` and `tracts.geojson`: organizer-facing 2,327-tract view
- `output/snap_gap.csv` and `snap_gap_metadata.json`: held-out model snapshot
- `output/tract_neighborhoods.csv` and `tract_nta_assignments.csv`: official NTA labels
- `output/summary.json`, inventories, quality flags, and input hashes

No transportation rate was invented. Source PDF numbers still need visual review
before operational use.
