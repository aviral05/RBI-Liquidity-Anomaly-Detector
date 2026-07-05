# RBI Liquidity Anomaly Detector

An unsupervised anomaly detection system that identifies liquidity stress in India's banking system using RBI's own daily operational data — not news, not market commentary, just the raw mechanics of how banks borrow from and park funds with the central bank.

## Motivation

Liquidity stress in the banking system typically becomes visible only after it's already a headline — a report, a rate decision, a news cycle. But RBI publishes granular daily data on its Liquidity Adjustment Facility (LAF) operations and repo/reverse-repo auctions, which already contains the earliest signals of that stress: banks shifting from routine, cheap borrowing toward expensive, last-resort emergency funding, or scrambling for liquidity at auction. This project surfaces that signal directly from the data, using unsupervised methods, without any labeled crisis data to train against.

## Data Sources

- **Liquidity Operations by RBI** — daily LAF volumes (Repo, Reverse Repo, MSF, SDF), Nov 2012–present
- **Repo/Reverse Repo Auctions under LAF** — daily auction-level bid data, Apr 2001–present

Both are publicly available via RBI's [DBIE portal](https://data.rbi.org.in/DBIE).

## Pipeline

| Script | Purpose |
|---|---|
| `cleaning.py` | Cleans and processes the Liquidity Operations dataset; computes MSF share of total borrowing |
| `cleaning2.py` | Cleans the auction dataset; computes bid-to-cover ratio, reconciling Fixed and Variable Rate auctions across their respective eras |
| `merger.py` | Merges both cleaned datasets on date |
| `modelling.py` | Builds features (rolling z-scores, persistence, surplus-parking dynamics), fits an Isolation Forest, and produces a composite 0–100 stress score |
| `aggregator.py` | Computes yearly stress summaries |
| `consolidation.py` | Combines outputs into a single dashboard-ready file |
| `app.py` | Streamlit dashboard |

## Methodology

**Features:**
- `msf_share` — MSF (emergency borrowing) as a share of total routine + emergency borrowing, computed only on days a repo auction occurred
- `bid_to_cover_combined` — ratio of bids received to bids accepted at auction, reconciled across Fixed and Variable Rate repo eras
- `msf_share_persistence` — rolling measure of sustained elevation, designed to separate genuine multi-week stress regimes from single-day calendar effects (e.g., fiscal year-end)
- `surplus_parking_zscore` — deviation in banks' surplus liquidity parked with RBI, capturing liquidity *paralysis* as distinct from liquidity *shortage*

**Model:** An Isolation Forest trained across all four features (tolerant of partial missingness — requires 3 of 4 to be present), combined with rolling z-scores into a percentile-ranked, equally-weighted composite stress score. Equal weighting was a deliberate choice in the absence of labeled data to optimize weights against; alternative weighting schemes were tested and rejected after they degraded validated results.

## Validated Findings

The model was checked against four independent historical liquidity stress episodes — three targeted, one discovered unprompted via the yearly aggregate:

| Episode | Period | Signature |
|---|---|---|
| Taper Tantrum | Jul–Sep 2013 | Liquidity shortage — sustained MSF reliance |
| NPA / PCA Disruption | 2017 | Liquidity paralysis — ~4x surplus parking vs. calm-year baseline |
| NBFC / Shadow Banking Crisis | Oct–Dec 2019 | Liquidity shortage — sustained MSF reliance (found via yearly aggregate, not targeted) |
| COVID-19 Onset | Feb–Mar 2020 | Auction competition spike, preceding lockdown by weeks |

Each crisis surfaces through a mechanistically distinct signature rather than a single generic "stress" pattern — the model distinguishes *shortage* from *paralysis* from *auction competition*.

## Known Limitations

- The model detects stress specifically as it manifests through the LAF/auction mechanism. Periods where RBI intervened through other tools (rate cuts, LTRO, OMO) may show a muted signal in this dataset even when real stress existed, since those instruments were deliberately excluded to avoid circularity (using RBI's own crisis-response tools as an input to detecting the crisis).
- The composite score is only computable on days with sufficient underlying auction/repo activity; some stretches — particularly during extended ultra-loose monetary policy — have genuinely sparse data.
- This is an anomaly detector, not a forecasting model — it identifies unusual current conditions, it does not predict future crises.

## Running It

```bash
pip install pandas numpy scikit-learn streamlit plotly openpyxl
streamlit run app.py
```

Requires `rbi_dashboard_data.csv` (included) or re-running the full pipeline from the raw RBI Excel exports.