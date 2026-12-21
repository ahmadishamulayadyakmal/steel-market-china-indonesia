# Steel market: China and Indonesia

[![CI](https://github.com/ahmadishamulayadyakmal/steel-market-china-indonesia/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmadishamulayadyakmal/steel-market-china-indonesia/actions/workflows/ci.yml)

**Question:** How much steel do China and Indonesia make and use, where is demand going to 2030, and what does the route (blast furnace or scrap-EAF) mean for carbon?

All chapters read one production table, `data/world_steel_production.csv`. This repo joins three earlier repos with their git history kept.

## Chapters

| Folder | Question | Earlier repo |
|---|---|---|
| `overview/` | How much steel does China make, where, and by which process? 2015-2025 | `china-steel-overview` (this repo's base) |
| `demand/` | Where is apparent steel use going to 2030, by sector? | `steel-demand-forecast` |
| `carbon/` | How much CO2 does the route decide, and how much scrap is there? | `steel-circular-carbon` |

Each folder has its own README, `data/SOURCES.md`, notebook and Streamlit app.

## Data

| Table | What | Source | Licence / terms | Vintage |
|---|---|---|---|---|
| `data/world_steel_production.csv` | Crude steel, China, India, Japan, Indonesia, world, 2015-2025 | worldsteel (World Steel in Figures 2026; ChinaData mirror) | Published statistics, transcribed by hand. Check worldsteel terms before reuse | WSIF 2026; country table Sep 2026; 2025 China and Indonesia are estimates |
| `overview/data/*.csv` | Provinces, process mix, trade, companies, 2026 year to date | NBS, GACC, BigMint, CREA, worldsteel | See `overview/data/SOURCES.md` | Per file in SOURCES.md |
| `demand/data/*.csv` | Apparent use, sector shares, drivers, logistics | worldsteel SRO and WSIF 2026, IISIA/SEAISI, NBS | See `demand/data/SOURCES.md` | China 2018-2020 from SRO Apr 2021 and Apr 2022; later years WSIF 2026 |
| `carbon/data/*.csv` | Route intensity, scrap, recycled share, Indonesia | worldsteel, BIR, IEA/IRENA, Global Energy Monitor | See `carbon/data/SOURCES.md` | Per file in SOURCES.md |

Code is MIT (see `LICENSE`). `data/README.md` explains the difference between production (18.6 Mt for Indonesia in 2024) and apparent consumption (18.3 Mt).

## Results

| Chapter | Result | n |
|---|---|---|
| overview | China crude steel 960.8 Mt in 2025, down 4.4% from 1005.1 Mt in 2024 and 9.8% below the 2020 peak of 1064.8 Mt. China share of world 52.0% | 11 years |
| demand | China apparent use 796.0 Mt in 2025, 16.6% below 2021. In a backtest (train 2018-2022, test 2023-2025) the flat naive forecast has the lowest error (MAPE 9.0%), Holt damped trend 12.9%, log-linear trend 20.5% | China 8 years, Indonesia 4 years |
| demand | Indonesia 2030 apparent use 24.5 Mt (scenario base, 22.5 low, 26.7 high). A scenario, not a fitted forecast | 4 years |
| carbon | BF-BOF 2.34 t CO2 per t steel, scrap-EAF 0.69 t. China runs 10.6% of steel through EAF | 4 routes |

## Results at a glance

Figures are built by `figures/make_figures.py` from the committed tables only (style in `figures/style.py`: Springer Nature column widths, 7 pt Times, Okabe-Ito colours). Each figure is in `figures/png/` (600 dpi) and `figures/pdf/`. The script asserts the plotted values against the numbers reported above. Run `python figures/make_figures.py` from the repo root (needs `matplotlib`, `pandas`, `statsmodels`).

![China and world crude steel production](figures/png/fig01_china_vs_world_production.png)

**Fig. 1.** Crude steel production of China and the world, 2015-2025 (n = 11 years; `data/world_steel_production.csv`, WSIF 2026 vintage; 2025 China is a worldsteel estimate). China peaked at 1064.8 Mt in 2020 and made 960.8 Mt in 2025, 52.0% of the world. Reading: world output is flat since 2020 and China is the part that falls.

![Four producers on a log axis](figures/png/fig02_producers_log.png)

**Fig. 2.** Crude steel production of China, India, Japan and Indonesia, 2015-2025 (same table, log axis). Reading: India (164.9 Mt in 2025) grows while Japan (80.7 Mt) falls; Indonesia (19.0 Mt, 2025 estimate) is about one fiftieth of China.

![China demand paths to 2030](figures/png/fig03_china_demand_forecast.png)

**Fig. 3.** China apparent steel use 2018-2025 (n = 8; 2018-2020 from worldsteel SRO releases, 2021-2025 from WSIF 2026) and the three model paths to 2030 in `demand/outputs/total_forecasts.csv`, plus the worldsteel SRO (Oct 2026) anchor for 2026-2027. Reading: the paths span 650.6 Mt (Holt damped) to 810.2 Mt (log-linear) for 2030. The repo has no prediction interval for China, so the spread between models is the only uncertainty shown.

![China backtest](figures/png/fig04_china_backtest.png)

**Fig. 4.** Backtest, train 2018-2022, test 2023-2025 (n = 3 test years). The test paths are recomputed with the code of `demand/src/forecast.py` and match `demand/outputs/metrics.csv` (MAPE 9.0, 12.8, 20.5%). Reading: the flat naive forecast beats both trend models, so the 2030 paths in Fig. 3 are not validated.

![Indonesia scenarios](figures/png/fig05_indonesia_scenarios.png)

**Fig. 5.** Indonesia apparent use 2021-2024 (n = 4) and the low, base and high growth scenarios (3.5, 5.0, 6.5 %/yr from 18.3 Mt) to 2030: 22.5, 24.5 and 26.7 Mt. The SEAISI 2025 forecast (19.6 Mt) is shown for comparison. Reading: this is a scenario band, not a statistical interval.

![CO2 by route](figures/png/fig06_co2_by_route.png)

**Fig. 6.** CO2 per tonne of crude steel by route, worldsteel 2024 (scope 1+2+3; DRI-EAF values are estimates). Reading: scrap-EAF emits 0.69 t, 70% less than BF-BOF at 2.34 t.

![China EAF share scenarios](figures/png/fig07_china_eaf_scenarios.png)

**Fig. 7.** China route CO2 for 960.8 Mt of steel at different EAF shares (`carbon/data/scenarios.csv`). Reading: reaching the 20% EAF target saves 149 Mt CO2 against the 2025 mix. These are arithmetic scenarios from the intensities in Fig. 6 at constant output, not forecasts.

![Recycled share](figures/png/fig08_recycled_share.png)

**Fig. 8.** Recycled steel use as a share of crude steel, latest year per country in `carbon/data/recycled_share.csv` (BIR; 2023 or 2025 as labelled). Reading: China uses 23.6% recycled steel, the lowest of the seven economies shown (the table has no figure for India or Indonesia).

## How to run

```bash
# one chapter, from its folder (overview, demand or carbon)
cd demand
pip install -r requirements.txt
python src/build_data.py && python src/forecast.py && python src/validate_data.py
streamlit run app/app.py
```

`overview` runs `python src/validate_data.py`. `carbon` runs `python src/build_clean_data.py && python src/validate_data.py`. Notebooks are in each `notebooks/` folder. CI (`.github/workflows/ci.yml`) runs these checks for all three chapters.

## Limits

- Indonesia has only 4 years of apparent use, so its forecast is a stated-assumption scenario.
- China demand 2018-2020 and 2021-2025 come from different worldsteel releases.
- Scenario numbers in `carbon/` are calculations from published intensities, not forecasts.
- Data are transcribed from published tables. Nothing here was re-downloaded when this repo was built.
- The notebooks were re-run locally in December 2026. CI runs data builds and validation scripts, not the notebooks.
