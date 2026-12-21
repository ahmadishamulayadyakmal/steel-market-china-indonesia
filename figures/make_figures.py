"""Build the README figures from the repo's committed tables only.

Run from anywhere:  python figures/make_figures.py
Every plotted value is read from a committed table; asserts tie the headline values to
the numbers the READMEs and demand/outputs/*.json report. The China backtest forecasts
are not saved in outputs/, so they are recomputed with the same code as demand/src/forecast.py
and asserted against demand/outputs/metrics.csv.
"""
import json
import pathlib

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

import style
from style import OI, SINGLE, DOUBLE, panel_letter

ROOT = pathlib.Path(__file__).resolve().parent.parent
prod = pd.read_csv(ROOT / "data" / "world_steel_production.csv").set_index("year")  # D17 single source
dem = pd.read_csv(ROOT / "demand/data/steel_demand.csv")
met = pd.read_csv(ROOT / "demand/outputs/metrics.csv")
fc = pd.read_csv(ROOT / "demand/outputs/total_forecasts.csv")
head = json.loads((ROOT / "demand/outputs/headline_numbers.json").read_text())
route = pd.read_csv(ROOT / "carbon/data/route_intensity.csv", encoding="utf-8", encoding_errors="replace")
scen = pd.read_csv(ROOT / "carbon/data/scenarios.csv")
rec = pd.read_csv(ROOT / "carbon/data/recycled_share.csv")

# ---- assertions against reported values (README "Results") ----
assert prod.loc[2025, "china_mt"] == 960.8 and prod.loc[2024, "china_mt"] == 1005.1
assert prod.loc[2020, "china_mt"] == 1064.8 == prod["china_mt"].max()
assert round(prod.loc[2025, "china_mt"] / prod.loc[2025, "world_mt"] * 100, 1) == 52.0
assert prod.loc[2024, "indonesia_mt"] == 18.6


def fc_series(country, scenario):
    s = fc[(fc.country == country) & (fc.scenario == scenario)].set_index("year")["total_demand_mt"]
    return s


# 1 China vs world production ------------------------------------------------------------
fig, ax = style.new(SINGLE, 58)
ax.plot(prod.index, prod.world_mt, color=OI["blue"], marker="o", label="World")
ax.plot(prod.index, prod.china_mt, color=OI["red"], marker="s", label="China")
ax.annotate("China peak\n1064.8 Mt (2020)", (2020, 1064.8), (2015.2, 1250), fontsize=7,
            arrowprops=dict(arrowstyle="-", lw=0.5))
ax.set_ylim(0, 2100)
ax.set_xlabel("Year")
ax.set_ylabel("Crude steel production (Mt)")
ax.legend(loc="lower right")
style.save(fig, "fig01_china_vs_world_production")

# 2 Four producers, log axis --------------------------------------------------------------
fig, ax = style.new(SINGLE, 58)
for col, lab, c, m in [("china_mt", "China", OI["red"], "s"), ("india_mt", "India", OI["orange"], "^"),
                       ("japan_mt", "Japan", OI["blue"], "D"), ("indonesia_mt", "Indonesia", OI["green"], "o")]:
    ax.plot(prod.index, prod[col], color=c, marker=m, label=lab)
ax.set_yscale("log")
ax.set_xlabel("Year")
ax.set_ylabel("Crude steel production (Mt, log scale)")
ax.legend(loc="center", bbox_to_anchor=(0.5, 0.4), ncol=2)
style.save(fig, "fig02_producers_log")

# 3 China demand: history, model paths to 2030, worldsteel SRO ------------------------------
cn = dem[dem.country == "China"].set_index("year")["demand_mt"]
fig, ax = style.new(SINGLE, 62)
ax.plot(cn.index, cn.values, color=OI["black"], marker="o", label="Apparent use (history)")
for sc, lab, c, ls in [("holt_trend", "Holt damped trend", OI["red"], "-"),
                       ("linear_trend", "Log-linear trend", OI["orange"], "--"),
                       ("naive_flat", "Naive (flat)", OI["blue"], ":")]:
    s = fc_series("China", sc)
    ax.plot([2025] + list(s.index), [cn.loc[2025]] + list(s.values), color=c, ls=ls, label=lab)
sro = fc_series("China", "sro_anchor")
ax.plot([2025] + list(sro.index), [cn.loc[2025]] + list(sro.values), color=OI["green"], marker="^",
        label="worldsteel SRO (Oct 2026)")
assert fc_series("China", "holt_trend").loc[2030] == head["china_holt_forecast_2030_mt"] == 650.6
assert fc_series("China", "linear_trend").loc[2030] == head["china_linear_forecast_2030_mt"]
assert sro.loc[2026] == head["china_sro_2026_mt"]
ax.axvspan(2025.5, 2030.3, color=OI["grey"], alpha=0.12, lw=0)
ax.set_xlim(2017.7, 2030.3)
ax.set_xlabel("Year")
ax.set_ylabel("China apparent steel use (Mt)")
ax.legend(loc="lower left")
style.save(fig, "fig03_china_demand_forecast")

# 4 Backtest: train 2018-2022, test 2023-2025 (same code as demand/src/forecast.py) ----------
y = cn.loc[2018:2025]
train, test = y.loc[2018:2022], y.loc[2023:2025]
holt = ExponentialSmoothing(train.reset_index(drop=True), trend="add", damped_trend=True,
                            seasonal=None).fit(optimized=True).forecast(3).values
naive = np.full(3, train.iloc[-1])
coef = np.polyfit(np.arange(5), np.log(train.values), 1)
lin = np.exp(np.polyval(coef, np.arange(5, 8)))
mp = met.set_index("model")["mape_pct"]
mape = lambda p: float(np.mean(np.abs((test.values - p) / test.values)) * 100)
for key, p in [("Holt damped trend", holt), ("Naive (last value)", naive), ("Linear trend (log)", lin)]:
    assert abs(mape(p) - mp[key]) < 0.01, key
assert round(mape(naive), 2) == head["china_backtest_naive_mape_pct"]
fig, ax = style.new(SINGLE, 62)
ax.plot(train.index, train.values, color=OI["black"], marker="o", label="Training data")
ax.plot(test.index, test.values, color=OI["black"], marker="o", mfc="white", label="Actual (test)")
for p, lab, c, ls in [(naive, "Naive", OI["blue"], ":"), (holt, "Holt damped", OI["red"], "-"),
                      (lin, "Log-linear", OI["orange"], "--")]:
    ax.plot(test.index, p, color=c, ls=ls, marker="o", ms=2.5, label=f"{lab} (MAPE {mape(p):.1f}%)")
ax.axvline(2022.5, color=OI["grey"], lw=0.5)
ax.set_xlabel("Year")
ax.set_ylabel("China apparent steel use (Mt)")
ax.legend(loc="lower left")
ax.set_ylim(560, 1060)
style.save(fig, "fig04_china_backtest")

# 5 Indonesia scenarios -------------------------------------------------------------------
idn = dem[dem.country == "Indonesia"].set_index("year")["demand_mt"]
lo, ba, hi = (fc_series("Indonesia", s) for s in ("low", "base", "high"))
assert (lo.loc[2030], ba.loc[2030], hi.loc[2030]) == (22.5, 24.52, 26.7)
fig, ax = style.new(SINGLE, 58)
ax.plot(idn.index, idn.values, color=OI["black"], marker="o", label="Apparent use (history)")
ax.fill_between([2024] + list(ba.index), [idn.loc[2024]] + list(lo.values),
                [idn.loc[2024]] + list(hi.values), color=OI["sky"], alpha=0.4, lw=0,
                label="Scenario range (3.5 to 6.5 %/yr)")
ax.plot([2024] + list(ba.index), [idn.loc[2024]] + list(ba.values), color=OI["blue"], label="Base (5.0 %/yr)")
ax.plot([2025], [head["indonesia_seaisi_2025_forecast_mt"]], marker="D", color=OI["red"], ls="",
        label="SEAISI 2025 forecast (19.6 Mt)")
ax.set_xlabel("Year")
ax.set_ylabel("Indonesia apparent steel use (Mt)")
ax.legend(loc="upper left")
style.save(fig, "fig05_indonesia_scenarios")

# 6 CO2 intensity by route ----------------------------------------------------------------
route = route.set_index("route")
order = ["Scrap-EAF", "DRI-EAF (natural gas)", "World average", "BF-BOF"]
vals = route.loc[order, "co2_t_per_t_crude_steel"]
assert vals["BF-BOF"] == 2.34 and vals["Scrap-EAF"] == 0.69
fig, ax = style.new(SINGLE, 52)
cols = [OI["green"], OI["orange"], OI["grey"], OI["red"]]
ax.barh(order, vals.values, color=cols, height=0.6)
for i, v in enumerate(vals.values):
    ax.text(v + 0.04, i, f"{v:.2f}", va="center")
ax.set_xlim(0, 2.8)
ax.set_xlabel("CO$_2$ per tonne of crude steel (t, scope 1+2+3, 2024)")
style.save(fig, "fig06_co2_by_route")

# 7 China CO2 if the EAF share changes (arithmetic from published intensities; see carbon/README) ---
c = scen[scen.scope == "China"].sort_values("scenario_eaf_pct")
assert c.base_total_co2_mt.nunique() == 1 and c.base_total_co2_mt.iloc[0] == 2080.2
labels = ["2025 actual\n(10.6 %)"] + [f"{v:g} %" for v in c.scenario_eaf_pct]
totals = [c.base_total_co2_mt.iloc[0]] + list(c.scenario_total_co2_mt)
fig, ax = style.new(SINGLE, 62)
b = ax.bar(range(len(totals)), totals, color=[OI["grey"]] + [OI["blue"]] * len(c), width=0.65)
for i, v in enumerate(totals):
    ax.text(i, v + 25, f"{v:.0f}", ha="center")
for i, s in enumerate(c.co2_saving_vs_baseline_mt, start=1):
    ax.text(i, 60, f"$-${s:.0f}", ha="center", color="white")
ax.set_xticks(range(len(totals)), labels)
ax.set_ylim(0, 2350)
ax.set_xlabel("EAF share of China crude steel (output held at 960.8 Mt)")
ax.set_ylabel("Route CO$_2$ (Mt)")
style.save(fig, "fig07_china_eaf_scenarios")

# 8 Recycled-steel share of crude steel, latest year per country ---------------------------
r = rec.dropna(subset=["recycled_share_pct"]).sort_values("year").groupby("country").tail(1)
r = r.sort_values("recycled_share_pct")
assert r.set_index("country").loc["China", "recycled_share_pct"] == 23.6
fig, ax = style.new(SINGLE, 62)
ax.barh([f"{a} ({int(b)})" for a, b in zip(r.country, r.year)], r.recycled_share_pct,
        color=[OI["red"] if k == "China" else OI["blue"] for k in r.country], height=0.65)
for i, v in enumerate(r.recycled_share_pct):
    ax.text(v + 1, i, f"{v:.1f}", va="center")
ax.set_xlim(0, 100)
ax.set_xlabel("Recycled steel use as share of crude steel (%)")
style.save(fig, "fig08_recycled_share")
