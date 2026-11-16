# BEACON Food Access Action Board — New York City edition

Neighborhood Action Desk for **New York City’s five boroughs** (Bronx, Brooklyn, Manhattan, Queens, Staten Island).

This repository is a new, standalone project seeded from
[BEACON-FAAB.v3](https://github.com/whatsgooglyKP/BEACON-FAAB.v3) (built for
DevFest Florida 2026). That original repository is unchanged. This edition
keeps **only the New York City five-borough records**.

Built as a solo project with Grok Bot (disclosed AI assistance).

## What it does / who it helps
Helps New York City food-access organizers compare **2,327 Census tracts**, inspect
plain-English evidence cards, and shortlist places for local follow-up. Place names
come from official NYC Neighborhood Tabulation Areas (NTAs); they are planning
geographies, not always a residential neighborhood identity.
The SNAP comparison is one supporting signal, not a measurement of food need.

Because NYC is dense with SNAP-authorized retailers, the USDA low-income/low-access
(LILA) screen is sparse here and is not used as the Neighborhood shortlist. The
app shortlist is the SNAP enrollment-gap model, which flags **15 of 2,327 tracts**
as likely under-enrolled relative to local conditions — a list of places to check,
not proof of unmet need. East Harlem (North) tract `36061017800` is on that list.

## Run the app
**New here? Follow [RUN_LOCALLY.md](RUN_LOCALLY.md) for step-by-step setup, with a Windows PowerShell section first.** On Windows PowerShell, the commands below are the same; run `cd app` and then `npm install` and `npm start` on separate lines.

Requires Node.js 20.19+ or 22.12+ (Vite 7), npm, and Python 3.
Cleaned data and static assets are included; no API key or Python packages are
needed to launch the app.

```bash
cd app
npm install && npm start
# Open http://localhost:5173/?tract=36061017800  (East Harlem example)
```

```bash
cd app
npm test       # builds and runs app tests
npm run build  # generates app/dist
```

See `app/README.md` and `app/DEMO_SCRIPT.md` for the demo.

## Pipeline and model
Run these commands from the repository root:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock.txt -r requirements-model.lock.txt
# After restoring the source snapshots described below:
.venv/bin/python clean.py --config pipeline_config.json
# Can run directly against the included cleaned outputs:
.venv/bin/python snap_gap_model.py
.venv/bin/python -m unittest discover -s tests -v
```

The cleaner also needs `pdftotext` (poppler-utils). Full pipeline/integration/drift
tests require the omitted raw snapshots. `audited_baseline/` contains regression
fixtures, not a second independent source. See `PIPELINE_README.md`,
`PIPELINE_DESIGN.md`, `VALIDATION.md`, and `MODEL_CARD.md`.

## Measured model results (NYC, not invented)
Ridge regression, 5-fold out-of-fold validation, on 2,231 of 2,327 tracts
(96 excluded for missing SNAP rate / non-household tracts):

| Metric | Ridge OOF | Naive mean OOF |
|---|---:|---:|
| MAE (percentage points) | 6.90 | 12.89 |
| R² (pooled OOF) | 0.679 | 0.000 |

Flags **15 of 2,327** tracts as likely under-enrolled under the documented
uncertainty rule. Example: East Harlem (North) tract `36061017800` — actual SNAP
13.3% vs expected 32.9%. See `MODEL_CARD.md` and `FINDINGS.md`.

## Data sources and restoring inputs
Source snapshots: November 2026; data vintages differ. Source collection:
https://drive.google.com/drive/folders/1zuwSZjkK3gcvEzNFPJ8THFRw9ulCgA-p

Restore `labor.zip`, `income.zip`, `snap.zip`, `grocery.zip`, `poverty.zip`,
`population.zip`, and `retailers.csv` into `raw/` from that collection. Those ACS
and SRAM archives already contain the three DataKind regions; the pipeline now
filters to the NYC five-borough allowlist. Archives and the large retailer source
are intentionally omitted from git. Small non-archive supporting sources, including
`small_business_ny.pdf`, are included. Exact source hashes and accepted schemas are in
`output/input_manifest.json` and `pipeline_config.json`; do not substitute newer
data without reviewing the config and provenance.

Restore `geography/tracts.zip` from
https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_36_tract.zip
and `geography/places.zip` from
https://www2.census.gov/geo/tiger/TIGER2024/PLACE/tl_2024_36_place.zip .
The included `geography/nyc_2020_tract_nta.csv` is the official NYC Department of
City Planning 2020 tract-to-NTA crosswalk (2,327 rows, one per NYC tract).
USDA access definitions:
https://www.ers.usda.gov/data-products/food-access-research-atlas/documentation/snap-authorized-retailer-access-map-reference-guide

## Limitations
ACS tract estimates can have wide error bars. Access flags refer to SNAP-authorized
retailers, not necessarily supermarkets. NTA labels are planning geographies.
Inputs are aggregate area data, not household eligibility or individual outcomes.
The small ridge-regression model estimates expected SNAP participation from six
non-SNAP factors, with out-of-fold comparisons and uncertainty screening. It does
not predict a food-need percentage, prove under-enrollment, or establish causality;
student eligibility and other unobserved factors can explain apparent gaps.
Verify findings with local partners before acting. See `MODEL_CARD.md` and
`FINDINGS.md` for scope, metrics, and caveats.

## Packaging
Included: app source/static assets/tests, cleaned outputs, pipeline/model code,
locked dependencies, regression fixtures, and methodology docs. Excluded:
node_modules, virtual environments, dist, archives, audit downloads, caches,
large raw retailer data, and files over 50 MB. No deployment or submission is
performed by publishing this repository.
