"""Download the raw public data and reduce it to small CSVs in data/.

Sources: SEC XBRL API (company revenue), U.S. Census Monthly Retail Trade
Survey (market size), Yahoo Finance (adjusted share prices).

Run:  python3 fetch_data.py [raw_folder]     (raw files already there are reused)
"""

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"
AGENT = "Mozilla/5.0 research-script"

# Dollar Tree is deliberately absent: divesting Family Dollar restated its
# revenue history, so its growth rates are not comparable over time.
CIKS = {
    "TGT": "0000027419", "WMT": "0000104169", "COST": "0000909832",
    "KR": "0000056873", "DG": "0000029534", "BJ": "0001531152",
    "TJX": "0000109198", "ROST": "0000745732", "BURL": "0001579298",
    "KSS": "0000885639", "M": "0000794367", "BBY": "0000764478",
    "FIVE": "0001177609", "GAP": "0000039911",
}
REVENUE_TAGS = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "Revenues",
]
CENSUS_ROWS = {
    "452": "general_merchandise", "445": "food_beverage",
    "446": "health_personal_care", "448": "clothing",
    "442,443": "furniture_electronics", "451": "sporting_hobby",
    "4541": "ecommerce_mail_order",
}


def download(job):
    url, path = job
    if not path.exists():
        subprocess.run(["curl", "-sf", "-m", "90", "-A", AGENT, "-o", str(path), url], check=True)


def quarterly_revenue(facts):
    """(revenue $bn, days) by period end; Q4 = full year minus first nine months."""
    best = {}
    for tag in REVENUE_TAGS:
        if tag not in facts:
            continue
        rows = pd.DataFrame(facts[tag]["units"]["USD"])
        rows["start"], rows["end"] = pd.to_datetime(rows["start"]), pd.to_datetime(rows["end"])
        rows = rows[rows["end"] >= "2018-06-01"].sort_values("filed")
        rows = rows.drop_duplicates(["start", "end"], keep="last")
        days = (rows["end"] - rows["start"]).dt.days
        quarters = {r.end: (r.val / 1e9, (r.end - r.start).days + 1) for r in rows[days.between(75, 120)].itertuples()}
        for year in rows[days.between(355, 375)].itertuples():
            nine_months = rows[(rows["start"] == year.start) & days.between(245, 290)]
            if year.end not in quarters and len(nine_months):
                last = nine_months.iloc[-1]
                quarters[year.end] = ((year.val - last["val"]) / 1e9, (year.end - last["end"]).days)
        if len(quarters) > len(best):
            best = quarters
    return best


def align(values):
    """Map fiscal period ends to the nearest Jan/Apr/Jul/Oct quarter end."""
    ends = pd.date_range("2018-07-31", "2026-10-31", freq="QE-OCT")
    out = {}
    for date, value in values.items():
        nearest = min(ends, key=lambda e: abs(e - date))
        if abs((nearest - date).days) <= 35:
            out[nearest] = value
    return pd.Series(out)


def census_monthly(path):
    frames = []
    for year in range(2018, 2027):
        sheet = pd.read_excel(path, sheet_name=str(year), header=None)
        months = sheet.iloc[4, 2:14]
        block = {}
        # The first block of each sheet is NOT seasonally adjusted, like company revenue.
        stop = sheet.index[sheet[1].astype(str).str.startswith("ADJUSTED")][0]
        for _, row in sheet.iloc[5:stop].iterrows():
            code = str(row[0]).strip()
            if code in CENSUS_ROWS:
                block[CENSUS_ROWS[code]] = pd.to_numeric(row[2:14], errors="coerce")
        frame = pd.DataFrame(block)
        labels = months.astype(str).str.replace(r"\(.\)|\.", "", regex=True).str.strip()
        frame.index = pd.to_datetime(labels, format="mixed", errors="coerce")
        frames.append(frame[frame.index.notna()])
    return pd.concat(frames).sort_index().dropna()


def main():
    raw = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
    raw.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(exist_ok=True)
    tickers = [t for t in CIKS] + ["SPY", "XRT"]
    jobs = [("https://www.census.gov/retail/mrts/www/mrtssales92-present.xlsx", raw / "census.xlsx")]
    jobs += [(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c}.json", raw / f"edgar_{t}.json")
             for t, c in CIKS.items()]
    jobs += [("https://query1.finance.yahoo.com/v8/finance/chart/" + t
              + "?period1=1640995200&period2=1798070400&interval=1d&events=div", raw / f"yahoo_{t}.json")
             for t in tickers]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(download, jobs))

    revenue, days = {}, {}
    for t in CIKS:
        facts = json.loads((raw / f"edgar_{t}.json").read_text())["facts"]["us-gaap"]
        quarters = quarterly_revenue(facts)
        revenue[t] = align({k: v[0] for k, v in quarters.items()})
        days[t] = align({k: v[1] for k, v in quarters.items()})
    pd.DataFrame(revenue).round(4).to_csv(DATA / "revenue_quarterly_usd_bn.csv", index_label="quarter_end")

    pd.DataFrame(days).to_csv(DATA / "revenue_quarter_length_days.csv", index_label="quarter_end")

    census_monthly(raw / "census.xlsx").to_csv(DATA / "census_retail_monthly_usd_mn.csv", index_label="month")

    prices = {}
    for t in tickers:
        r = json.loads((raw / f"yahoo_{t}.json").read_text())["chart"]["result"][0]
        dates = pd.to_datetime(r["timestamp"], unit="s").normalize()
        prices[t] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=dates)
    pd.DataFrame(prices).round(4).to_csv(DATA / "prices_adjusted_daily.csv", index_label="date")


if __name__ == "__main__":
    main()
