# Test results — New York City edition

Measured 11/15/2026 (America/New_York) after switching the pipeline from the
Central Florida allowlist to New York City’s five boroughs and rerunning the
cleaner and SNAP-gap model. These counts were produced by the tests and the
pipeline; they are not invented.

## Pipeline
`clean.py` built **2,327** tracts in about 42 seconds (exit 0). Review report
was non-blocking (PDF numeric extraction still requires visual review, same
gate as the Florida edition).

`snap_gap_model.py` results (also written to `MODEL_CARD.md`):

- 2,327 tracts total; 2,231 modeled; 96 excluded
- Ridge 5-fold OOF MAE **6.9045** pp vs naive-mean baseline **12.8919** pp
- Pooled OOF R² **0.6794** vs baseline **0.0000**
- Labels: **15** likely under-enrolled, 96 unavailable, 2,216 uncertain

## Automated tests
- Python: `.venv/bin/python -m unittest discover -s tests -v` — **18 passed, 0 failed**
  (cleaner contracts, SNAP-gap contracts, optional WeasyPrint one-page East Harlem brief, golden-batch integration/idempotence, drift review)
- App: `cd app && npm test` — **39 passed, 0 failed**
  (domain, desk, SNAP-gap view, prepare-data freshness, compiled UI workflows)

Integration compared a fresh `clean.py` run to `audited_baseline/` and confirmed
a second run produced identical CSV/GeoJSON bytes (runtime in `run_info.json`
is excluded from byte-idempotence, same as before).

## Screening notes that differ from the Florida edition
USDA straight-line LILA is rare in dense NYC (7 tracts). After the app’s quality
filters (complete core, no small-denominator proxy, not group-quarters), the
default straight-line shortlist has **0** candidates. Driving-distance LILA with
the same filters has **4** candidates. The SNAP-gap shortlist of **15** tracts is
the more useful model output here. Official NTA labels were assigned to all
2,327 tracts.
