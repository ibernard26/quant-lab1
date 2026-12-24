"""How much market share did Target lose during the 2025-26 boycott, and how
much of that can be pinned on the boycott?

Run:  python3 analysis.py      (reads data/, writes results.json and figures/)
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import nnls

HERE = Path(__file__).parent
DATA = HERE / "data"

PRE = slice("2023-04-30", "2025-01-31")       # 8 quarters before
BOYCOTT = slice("2025-04-30", "2026-01-31")   # Feb 2025 - Jan 2026
RECOVERY = slice("2026-04-30", "2026-10-31")  # Feb 2026 - Oct 2026
STAPLES = ["WMT", "COST", "KR", "DG", "BJ"]
DISCRETIONARY = ["TJX", "ROST", "BURL", "KSS", "M", "BBY", "FIVE", "GAP"]


def load():
    def read(name):
        return pd.read_csv(DATA / name, index_col=0, parse_dates=True)
    per_day = read("revenue_quarterly_usd_bn.csv") / read("revenue_quarter_length_days.csv")
    return per_day, read("census_retail_monthly_usd_mn.csv"), read("prices_adjusted_daily.csv"), read("target_comps.csv")


def yoy(frame):
    """Year-over-year growth in percent. Quarterly data, so 4 rows back."""
    return 100 * (frame / frame.shift(4) - 1)


# ---------------------------------------------------------------- market share
def market_per_day(census, columns):
    """Census sales in $bn per day, for quarters ending Jan/Apr/Jul/Oct."""
    grouped = census[columns].sum(axis=1).resample("QE-OCT")
    total = grouped.sum()[grouped.count() == 3] / 1000
    days = pd.Series([(d - (d - pd.offsets.MonthEnd(3))).days for d in total.index], total.index)
    return total / days


def share_table(per_day, census):
    return pd.DataFrame({
        "general_merchandise": 100 * per_day["TGT"] / market_per_day(census, ["general_merchandise"]),
        "broad_basket": 100 * per_day["TGT"] / market_per_day(census, list(census.columns)),
    }).dropna()


def trend_gap(share, start="2022-04-30"):
    """Percent gap between actual share and its own pre-boycott trend + seasonality."""
    y = np.log(share[start:])
    t = np.arange(len(y))
    x = np.column_stack([np.ones(len(y)), t] + [(y.index.month == m).astype(float) for m in (4, 7, 10)])
    pre = np.asarray(y.index <= "2025-01-31")
    beta = np.linalg.lstsq(x[pre], y[pre], rcond=None)[0]
    return 100 * (np.exp(y - x @ beta) - 1), 100 * (np.exp(4 * beta[1]) - 1)


# --------------------------------------------------- difference-in-differences
def did(growth, unit, controls, window, base=PRE):
    gap = growth[unit] - growth[controls].mean(axis=1)
    return gap[window].mean() - gap[base].mean()


def did_with_placebos(growth, controls, window):
    """Treat every control as if it were boycotted; rank Target among them."""
    effect = did(growth, "TGT", controls, window)
    placebos = {c: did(growth, c, [k for k in controls if k != c], window) for c in controls}
    extreme = sum(abs(v) >= abs(effect) for v in placebos.values())
    return effect, placebos, (1 + extreme) / (1 + len(placebos))


# ----------------------------------------------------------- synthetic control
def synthetic_weights(target, donors):
    """Non-negative weights summing to one that best reproduce `target`."""
    # A heavily weighted extra row (sum of weights = 1) enforces the constraint.
    penalty = 1e4
    a = np.vstack([donors, np.full(donors.shape[1], penalty)])
    weights = nnls(a, np.append(target, penalty))[0]
    return weights / weights.sum()


def synthetic_control(growth, unit, donors, pre):
    w = synthetic_weights(growth.loc[pre, unit].to_numpy(), growth.loc[pre, donors].to_numpy())
    fitted = pd.Series(growth[donors].to_numpy() @ w, growth.index)
    return growth[unit] - fitted, dict(zip(donors, w)), fitted


# ----------------------------------------------------------------- event study
def event_study(prices, date, benchmarks, windows=((0, 1), (0, 5), (0, 20))):
    """Cumulative abnormal return vs. a market/peer model fitted on earlier days."""
    r = np.log(prices).diff().dropna()
    x = np.column_stack([np.ones(len(r))] + [r[b].mean(axis=1) for b in benchmarks])
    y = r["TGT"].to_numpy()
    i = r.index.searchsorted(pd.Timestamp(date))
    est = slice(i - 250, i - 20)
    beta = np.linalg.lstsq(x[est], y[est], rcond=None)[0]
    resid = y - x @ beta
    sigma = resid[est].std(ddof=x.shape[1])
    out = {}
    for a, b in windows:
        car = resid[i + a:i + b + 1].sum()
        out[f"[{a},+{b}]"] = {"car_pct": 100 * car, "t": car / (sigma * np.sqrt(b - a + 1))}
    return out


def main():
    per_day, census, prices, comps = load()
    growth = yoy(per_day)
    controls = STAPLES + DISCRETIONARY
    res = {}

    shares = share_table(per_day, census)
    res["share"] = {}
    for col in shares:
        s = shares[col]
        gap, trend = trend_gap(s)
        res["share"][col] = {
            "FY2022": s["2022-04-30":"2023-01-31"].mean(), "FY2023": s["2023-04-30":"2024-01-31"].mean(),
            "FY2024": s["2024-04-30":"2025-01-31"].mean(), "FY2025": s[BOYCOTT].mean(),
            "first9m_2024": s["2024-04-30":"2024-10-31"].mean(), "first9m_2025": s["2025-04-30":"2025-10-31"].mean(),
            "first9m_2026": s[RECOVERY].mean(),
            "pre_trend_pct_per_year": trend,
            "gap_vs_trend_boycott_pct": gap[BOYCOTT].mean(), "gap_vs_trend_recovery_pct": gap[RECOVERY].mean(),
        }

    res["did"] = {}
    for name, group in {"all_peers": controls, "staples": STAPLES, "discretionary": DISCRETIONARY}.items():
        for wname, w in {"boycott": BOYCOTT, "recovery": RECOVERY}.items():
            effect, placebos, p = did_with_placebos(growth, group, w)
            res["did"][f"{name}_{wname}"] = {"effect_pp": effect, "placebo_p": p, "placebos": placebos}
    everyone = growth[["TGT"] + controls]
    res["mean_growth"] = {k: everyone[w].mean().to_dict()
                          for k, w in {"pre": PRE, "boycott": BOYCOTT, "recovery": RECOVERY}.items()}
    # Did Target's gap already exist? The same contrast one year too early.
    gap = growth["TGT"] - growth[controls].mean(axis=1)
    res["gap_by_quarter"] = {str(k.date()): v for k, v in gap["2023-04-30":].items()}
    res["fake_date_2024_pp"] = gap["2024-04-30":"2025-01-31"].mean() - gap["2023-04-30":"2024-01-31"].mean()
    res["leave_one_out"] = {c: did(growth, "TGT", [k for k in controls if k != c], BOYCOTT) for c in controls}

    # The answer depends on what "normal" means, so vary the baseline too.
    baselines = {"FY2023-24": PRE, "FY2024 only": slice("2024-04-30", "2025-01-31")}
    groups = {"all_peers": controls, "staples": STAPLES, "discretionary": DISCRETIONARY}
    res["sensitivity_pp"] = {f"{g} | {b}": did(growth, "TGT", cols, BOYCOTT, base)
                             for g, cols in groups.items() for b, base in baselines.items()}

    # Donors need complete data; Ross has not reported its latest quarter.
    panel = growth["2022-04-30":].drop(columns=["ROST"])
    pre = panel.index <= "2025-01-31"
    donors = [c for c in controls if c != "ROST"]
    effect, weights, fitted = synthetic_control(panel, "TGT", donors, pre)

    def ratio(e, w=BOYCOTT):
        return np.sqrt((e[w] ** 2).mean()) / np.sqrt((e[pre] ** 2).mean())
    placebo = {}
    for d in donors:
        placebo[d] = synthetic_control(panel, d, [k for k in donors if k != d], pre)[0]
    rank = sum(ratio(e) >= ratio(effect) for e in placebo.values())
    res["synthetic"] = {
        "weights": {k: v for k, v in weights.items() if v > 0.01},
        "pre_rmse_pp": float(np.sqrt((effect[pre] ** 2).mean())),
        "boycott_gap_pp": effect[BOYCOTT].mean(), "recovery_gap_pp": effect[RECOVERY].mean(),
        "rmspe_ratio": ratio(effect), "placebo_p": (1 + rank) / (1 + len(donors)),
        "by_quarter": {str(k.date()): v for k, v in effect.items()},
    }

    peers = [c for c in controls if c in prices]
    events = {"DEI rollback 2025-01-24": "2025-01-24", "Target Fast starts 2025-03-05": "2025-03-05",
              "Target Fast ends 2026-03-11": "2026-03-11"}
    res["events"] = {k: event_study(prices, d, [["SPY"], peers]) for k, d in events.items()}

    def total_return(col, a, b):
        window = prices[col][a:b]
        return 100 * (window.iloc[-1] / window.iloc[0] - 1)
    res["stock"] = {}
    for label, (a, b) in {"boycott": ("2025-01-23", "2026-03-11"), "after": ("2026-03-11", "2026-12-23")}.items():
        res["stock"][label] = {"TGT": total_return("TGT", a, b), "SPY": total_return("SPY", a, b),
                               "peer_median": float(np.median([total_return(p, a, b) for p in peers]))}

    revenue = pd.read_csv(DATA / "revenue_quarterly_usd_bn.csv", index_col=0, parse_dates=True)["TGT"]
    base = revenue["2024-04-30":"2025-01-31"].sum()
    res["revenue"] = {"FY2024_bn": base, "FY2025_bn": revenue[BOYCOTT].sum()}
    estimates = list(res["sensitivity_pp"].values()) + [res["synthetic"]["boycott_gap_pp"]]
    res["shortfall"] = {"smallest_pp": max(estimates), "largest_pp": min(estimates),
                        "smallest_bn": -max(estimates) / 100 * base, "largest_bn": -min(estimates) / 100 * base}
    res["comps"] = {k: comps.loc[w, ["comp_sales", "traffic", "avg_ticket", "stores", "digital"]].mean().to_dict()
                    for k, w in {"FY2023": slice("2023-04-30", "2024-01-31"), "FY2024": slice("2024-04-30", "2025-01-31"),
                                 "boycott": BOYCOTT, "recovery": RECOVERY}.items()}

    (HERE / "results.json").write_text(json.dumps(res, indent=1, default=float))
    shares.to_csv(DATA / "derived_market_share_pct.csv", index_label="quarter_end")
    return res, shares, growth, effect, fitted, placebo


if __name__ == "__main__":
    results = main()[0]
    print(json.dumps(results, indent=1, default=lambda v: round(float(v), 3)))
