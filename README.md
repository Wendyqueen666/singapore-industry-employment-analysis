# Sectoral Investment Priorities and Workforce Planning

**Singapore six-industry comparison and employment scenarios | Wen Zhang**

Related internship: Tractus Asia, June–August 2025. This public-data supplement was prepared in December 2026; it is not presented as an original 2025 internship deliverable.

## Six-Industry Benchmark: Observed 2023 Statistics

| Manufacturing cluster | Employment | VA per worker (S$000) | VA / output |
|---|---:|---:|---:|
| Electronics | 60,406 | 658.2 | 23.9% |
| Chemicals | 26,165 | 775.3 | 21.3% |
| Biomedical manufacturing | 26,481 | 565.6 | 39.3% |
| Precision engineering | 90,727 | 190.8 | 33.4% |
| Transport engineering | 73,199 | 120.7 | 27.1% |
| General manufacturing | 86,147 | 88.1 | 28.1% |

Source: MTI Economic Survey of Singapore 2024, Statistical Appendix Table A8.2; underlying EDB data, SSIC 2020. The six clusters total 363,125 workers, S$411.193 billion output and S$108.755 billion value added (VA).

```text
VA per worker = value added / employment
VA share of output = value added / output * 100
```

Chemicals leads in average VA per worker; precision engineering has the largest workforce; biomedical manufacturing leads in VA/output. These measures support different policy objectives and do not identify a single optimal recipient of subsidies. Average ratios do not measure marginal employment creation, supplier spillovers or fiscal returns.

## 2026 Employment Scenarios

![Low, base and high employment scenarios](industry_employment_scenarios.png)

| Manufacturing cluster | Low | Base | High |
|---|---:|---:|---:|
| Electronics | 56,094 | 57,956 | 60,200 |
| Chemicals | 25,497 | 25,819 | 26,290 |
| Biomedical manufacturing | 25,619 | 26,124 | 26,694 |
| Precision engineering | 81,042 | 82,013 | 87,139 |
| Transport engineering | 69,941 | 76,346 | 77,160 |
| General manufacturing | 77,089 | 77,711 | 81,243 |

Units: persons. These are model-based employment levels, not observed results, additional jobs caused by investment, or official government forecasts. The employment history uses SSIC 2025, 2000–2025; 2025 is preliminary. Its classification vintage is kept separate from the 2023 benchmark.

### Model Evaluation

| Stage | Period | Procedure |
|---|---|---|
| Model selection | 2010–2017 | Rolling one-step MAPE comparison: persistence, mean log-growth drift, median log-growth drift |
| Error calibration | 2018–2024 | Seven log(actual / raw forecast) errors per sector |
| Retrospective holdout | 2025 | Raw forecast MAPE 1.71%; maximum sector error 5.26% |
| Scenario calculation | 2026 | Raw forecast multiplied by exp(P10), exp(P50), exp(P90) of calibration errors |

The holdout score evaluates raw forecasts, not P50-adjusted base estimates, and uses revised historical data rather than real-time vintages. Seven calibration errors cannot guarantee future percentile coverage.

[Benchmark calculations](results/benchmark_results.json) · [Forecast results and backtests](results/forecast_analysis.json) · [Python analysis](analyze.py).

---

# Singapore industry benchmarks and employment forecasts

Prepared December 12, 2026. Supplementary public-data analysis; no claim that it is a historical Tractus Asia work product or client-adopted recommendation.

## What is real, calculated, or predicted?

1. Observed benchmark: six manufacturing clusters, 2023, from MTI Economic Survey of Singapore 2024, Statistical Appendix Table A8.2 (PDF page 50). Underlying data: EDB. SSIC 2020. Original official PDF is included.
2. Observed employment history: 26 annual observations (2000-2025) per cluster, plus total manufacturing, from SingStat M355151 via data.gov.sg. Updated November 19, 2026; SSIC 2025; 2025 is preliminary. Saved numeric UI extraction is included, not an original CSV download.
3. Derived ratios: arithmetic calculations from the archived benchmark, with source totals and formulas documented.
4. Model estimates: employment levels for 2026 under low/base/high empirical reference outcomes, calibrated from historical one-step forecast errors. These are not observed jobs, official government forecasts, policy effects, guaranteed probabilities, or subsidy-related new jobs.

No arbitrary project investment, assumed output target, subsidy budget, resident share or supplier multiplier enters the final forecast model. Statistical forecasting still depends on trend/error stability; it is not assumption-free.

## Sources and statistical vintage

Benchmark: https://isomer-user-content.by.gov.sg/1004/18aad920-80ac-4c23-a55b-00a49fbe0de6/SA_AES2024.pdf#page=50

Employment history: https://data.gov.sg/datasets/d_bccdf7ae697389c5a7e8c3f9005a852a/view

The source publishes all manufacturing establishments and labels 2025 preliminary. This is Singapore-only analysis, not an ASEAN-wide panel or a manufacturing/services comparison. Original benchmark and current employment source use different statistical vintages/classifications. General manufacturing 2023 is 86,147 in archived SSIC 2020 and 83,492 in the updated SSIC 2025 history. No ratio merges the two. The original benchmark total is 363,125; the current history total for that year is 360,470. These differences are explicitly disclosed, not silently reconciled.

Direct data APIs returned HTTP 403 in this environment. Employment values were therefore retrieved from the official browser-visible data explorer across its three pages. `raw/employment_ui_rows.json` preserves the six cluster rows and total in source order, with columns 2025, 2024, ..., 2000. Computation does not need a live API or API key.

## Reproduce

Python 3.12. Requirements record the versions used. Numerical forecasts use the Python standard library; PDF extraction uses PyMuPDF; report production uses python-docx and matplotlib.

```bash
python benchmark_analysis.py
python analyze.py
python build_report.py
```

The Word report is generated locally. Numerical reproduction does not require rendering Word to PDF. The included original PDF supports offline benchmark extraction. If removed, benchmark_analysis.py attempts to download that exact public source.

## Forecast method

- Candidate models: persistence, mean log-growth drift, median log-growth drift. Growth methods use up to the last ten annual changes.
- Rolling one-step model selection: targets 2010-2017 (8 years per method per sector), chosen on mean absolute percentage error.
- Independent error calibration: targets 2018-2024 (7 years per selected method). Error is log(actual / raw forecast).
- Low, base and high: raw forecast times exp(P10, P50, P90) of calibration errors, using linearly interpolated sample quantiles.
- Retrospective holdout: 2025 values are excluded from model selection and error calibration, and then compared with raw point predictions. Across-sector raw holdout MAPE is 1.7144%; maximum sector error is 5.2609%.
- 2026 forecast: incorporate the preliminary 2025 employment level, using the selected method and previously fixed calibration errors.

The base P50-adjusted scenario is not the same as the raw point forecast used in the reported holdout MAPE. Seven calibration errors per sector are too few to establish stable tail probabilities. No 80% coverage guarantee is claimed. The retrospective test uses the latest revised historical data, not real-time historical vintages. A structural break or later revisions may change outcomes and estimates. 2026 is the target calendar year; these are model projections prepared late in 2026, not forecasts issued during a 2025 internship.

## Files

- benchmark_analysis.py: official benchmark extraction, arithmetic indicators and accounting checks.
- analyze.py: chronological model selection, calibration, holdout check and final forecasts.
- build_report.py: five-page editable report and comparison figure.
- raw/SA_AES2024.pdf and raw/source_table_text.txt: archived benchmark source and extraction.
- raw/employment_ui_rows.json: preserved official employment-history numeric UI extraction.
- results/benchmark_results.json: benchmark provenance, indicators and findings.
- results/forecast_analysis.json: forecast source metadata, all model scores, backtests, final estimates and checks.
- results/model_selection.json, backtests.json, forecast_results.json: focused calculation outputs.
- results/official_observations.json, derived_indicators.json, validation.json: benchmark inputs, unrounded calculations and accounting validation.

Checks include 26-year cluster-to-total reconciliation, no target-year leakage when later outcomes are perturbed, monotonic low/base/high values, source accounting, rounding, share sums and weighted-average identities. These numerical checks do not establish causal validity.
