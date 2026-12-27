# Project notes

## Data
- Source: Our World in Data, WHO Global Health Observatory, "Estimated number of malaria deaths".
- Coverage: African countries in the series, yearly, 2000 to 2024.
- Limitation: these are modelled estimates, not counts reported by health facilities. The data is yearly, so it cannot show weekly outbreaks.

## Decisions
- Used ISO codes to filter African countries, because names are spelled differently across datasets.
- Held back the last 5 years to test forecasts, and forecast 3 years ahead.
- Compared a baseline (last value repeated) against Holt's trend model.
- Used MAPE as well as MAE, because absolute errors are not comparable across countries of different sizes.

## Results so far
- Data: 1,226 rows, 50 countries; 49 had enough history to forecast.
- Median MAPE: baseline 7.8%, Holt 13.3%. The baseline is more accurate for the typical country.
- Holt wins on MAE in 17 of 49 countries.
- Alert rule (mean + 2 standard deviations of earlier years): 61 flags across 19 countries, about 6% of testable years.
- Flags are statistical signals, not confirmed outbreaks. Rising trends can trigger flags because the historical mean lags behind.
- Random Forest (trained on all countries, data up to 2019): median MAPE 12.6% on 2020-2024. It beats the baseline in 21 of 46 countries.
- Backtest (7 starting points, 2015-2021, 3 years ahead), median error: baseline 9.1%, Random Forest 11.1%, Holt 14.1%.
- Conclusion: with only yearly death estimates as input, the ML model does not beat the simple baseline.
- Cholera: reported cases, 2000-2024, 630 rows, 50 countries. Only 4 countries have all 25 years.
- Cholera has trends and alerts only, because gaps make country forecasts unreliable.
- Cholera alerts: above mean + 2 standard deviations of at least 5 earlier reported years, and at least 100 cases.

## Open questions
- Should the alert rule (Step 11) flag years above the historical mean plus 2 standard deviations?
- Can we add a second disease, such as cholera, using the same pipeline?
