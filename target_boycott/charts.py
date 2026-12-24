"""Draw the four report figures.   Run:  python3 charts.py"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import analysis

OUT = Path(__file__).parent / "figures"
BLUE, ORANGE, INK, MUTED, GRID, GRAY = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6", "#b8b8b8"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True})


def canvas(title, subtitle, height=4.6, grid="y"):
    fig, ax = plt.subplots(figsize=(9, height), dpi=160)
    fig.subplots_adjust(top=0.80, left=0.09, right=0.93, bottom=0.13)
    fig.text(0.03, 0.94, title, fontsize=14, weight="bold")
    fig.text(0.03, 0.88, subtitle, fontsize=10.5, color=MUTED)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.tick_params(length=0)
    return fig, ax


def fiscal(index):
    """'Q1 24' style labels. Target's Q1 ends in April; Q4 ends the next January."""
    quarter = {4: 1, 7: 2, 10: 3, 1: 4}
    return [f"Q{quarter[d.month]}\n{d.year - (d.month == 1)}" for d in index]


def shade(ax, index, y):
    """Mark the boycott year on an axis whose x positions are 0..n-1."""
    a = list(index).index(pd.Timestamp("2025-04-30"))
    ax.axvspan(a - 0.5, a + 3.5, color="#f2f2f2", zorder=0)
    ax.text(a + 1.5, y, "Boycott year", ha="center", va="top", color=MUTED, fontsize=10)


def main():
    OUT.mkdir(exist_ok=True)
    res, _, growth, effect, fitted, _ = analysis.main()
    per_day, census, _, comps = analysis.load()

    # Trailing four quarters removes the holiday spike from the share line.
    target = per_day["TGT"].rolling(4).mean()
    market = analysis.market_per_day(census, ["general_merchandise"]).rolling(4).mean()
    share = (100 * target / market).dropna()["2022-04-30":]
    fig, ax = canvas("Target lost share in the boycott year, then won part of it back",
                     "Target revenue as % of U.S. general merchandise store sales, trailing four quarters")
    ax.plot(range(len(share)), share, color=BLUE, lw=2)
    ax.set_ylim(10.8, 12.6)
    for d in ("2025-01-31", "2026-01-31", "2026-10-31"):
        i = share.index.get_loc(pd.Timestamp(d))
        ax.plot(i, share.iloc[i], "o", ms=8, color=BLUE, mec="white", mew=2)
        below = d == "2026-01-31"
        ax.annotate(f"{share.iloc[i]:.1f}%", (i, share.iloc[i]), (0, -18 if below else 10),
                    textcoords="offset points", ha="center")
    shade(ax, share.index, 12.55)
    ax.set_xticks(range(len(share)), fiscal(share.index), fontsize=8.5)
    ax.yaxis.set_major_formatter("{x:.1f}%")
    fig.savefig(OUT / "1_market_share.png")

    fig, ax = canvas("Shopper visits fell all through the boycott year, then rebounded",
                     "Change in number of transactions vs. a year earlier, comparable sales base")
    traffic = comps["traffic"]
    ax.bar(range(len(traffic)), traffic, width=0.55, color=BLUE)
    ax.axhline(0, color=MUTED, lw=0.8)
    for i in (1, 11, 14):
        v = traffic.iloc[i]
        ax.annotate(f"{v:+.1f}%", (i, v), (0, 4 if v > 0 else -14), textcoords="offset points", ha="center")
    ax.set_ylim(-6, 7)
    shade(ax, traffic.index, 6.8)
    ax.set_xticks(range(len(traffic)), fiscal(traffic.index), fontsize=8.5)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
    fig.savefig(OUT / "2_traffic.png")

    fig, ax = canvas("Target trailed its statistical twin in every quarter of the boycott year",
                     "Revenue growth vs. a year earlier; the twin is the mix of peers that best matched Target through 2024")
    x = range(len(effect))
    ax.plot(x, fitted, color=ORANGE, lw=2, label="Statistical twin")
    ax.plot(x, growth["TGT"][effect.index], color=BLUE, lw=2, label="Target")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_ylim(-7, 9.5)
    shade(ax, effect.index, 9.3)
    ax.set_xticks(x, fiscal(effect.index), fontsize=8)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
    ax.legend(frameon=False, loc="lower right", ncols=2)
    fig.savefig(OUT / "3_synthetic_control.png")

    did = res["did"]["all_peers_boycott"]
    names = {"TGT": "Target", "WMT": "Walmart", "COST": "Costco", "KR": "Kroger", "DG": "Dollar General",
             "BJ": "BJ's", "TJX": "TJX", "ROST": "Ross", "BURL": "Burlington", "KSS": "Kohl's",
             "M": "Macy's", "BBY": "Best Buy", "FIVE": "Five Below", "GAP": "Gap"}
    bars = pd.Series({**did["placebos"], "TGT": did["effect_pp"]}).sort_values(ascending=False)
    fig, ax = canvas("Target's slowdown was large, but not unusual enough to be proof",
                     "Change in growth relative to other retailers, boycott year vs. prior two years (percentage points)",
                     height=5.6, grid="x")
    fig.subplots_adjust(left=0.17)
    ax.barh([names[k] for k in bars.index], bars, height=0.55, color=[BLUE if k == "TGT" else GRAY for k in bars.index])
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.annotate(f"{bars['TGT']:+.1f}", (bars["TGT"], list(bars.index).index("TGT")), (-6, 0),
                textcoords="offset points", ha="right", va="center")
    ax.set_xlim(-6, 10)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}" if v else "0")
    fig.savefig(OUT / "4_placebo_test.png")


if __name__ == "__main__":
    main()
