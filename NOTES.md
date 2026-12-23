# Project notes

## Data
- Source: Our World in Data, "Total deaths from malaria among both sexes" (Global Burden of Disease estimates).
- Coverage: 54 African countries, yearly, about 22 years each.
- Limitation: these are modelled estimates, not counts reported by health facilities. The data is yearly, so it cannot show weekly outbreaks.

## Decisions
- Used ISO codes to filter African countries, because names are spelled differently across datasets.
- Held back the last 5 years to test forecasts, and forecast 3 years ahead.
- Compared a baseline (last value repeated) against Holt's trend model.
- Used MAPE as well as MAE, because absolute errors are not comparable across countries of different sizes.

## Results so far
- Median MAPE: baseline 9.2%, Holt 15.9%. The baseline is more accurate for most countries.
- Holt wins in 19 of 54 countries, including Gabon (6.8% vs 8.0%) but not Nigeria (13.6% vs 7.0%).
- Holt overreacts in high-burden countries (Nigeria, Mali, DRC).
- Alert rule (mean + 2 standard deviations of earlier years): 52 flags across 17 countries, about 6% of testable years.
- Flags are statistical signals, not confirmed outbreaks. Rising trends can trigger flags because the historical mean lags behind.

## Open questions
- Should the alert rule (Step 11) flag years above the historical mean plus 2 standard deviations?
- Can we add a second disease, such as cholera, using the same pipeline?