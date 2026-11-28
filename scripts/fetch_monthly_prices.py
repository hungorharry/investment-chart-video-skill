import argparse
import datetime
import json
import urllib.request


def fetch_one(ticker: str, p1: int, p2: int) -> dict[str, float]:
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        f"?interval=1mo&period1={p1}&period2={p2}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=15).read())
    result = data["chart"]["result"][0]
    ts = result["timestamp"]
    closes = result["indicators"]["adjclose"][0]["adjclose"]

    by_month: dict[str, float] = {}
    for t, c in zip(ts, closes):
        if c is None:
            continue
        ym = datetime.datetime.fromtimestamp(t, datetime.UTC).strftime("%Y-%m")
        by_month[ym] = round(float(c), 2)
    return by_month


def main():
    parser = argparse.ArgumentParser(description="Fetch real split-adjusted monthly prices from Yahoo Finance.")
    parser.add_argument("--ticker", help="Single ticker, e.g. NVDA, AAPL, BTC-USD")
    parser.add_argument("--tickers", help="Comma-separated tickers for comparison, e.g. FPT.VN,VNM.VN")
    parser.add_argument("--start", default="2016-01-01", help="Start date YYYY-MM-DD")
    parser.add_argument("--out", default="monthly.json", help="Output JSON path")
    args = parser.parse_args()

    raw = args.tickers or args.ticker
    if not raw:
        raise SystemExit("Provide --ticker or --tickers")
    tickers = [t.strip() for t in raw.split(",") if t.strip()]

    dt = datetime.datetime.strptime(args.start, "%Y-%m-%d").replace(tzinfo=datetime.UTC)
    p1 = int(dt.timestamp())
    p2 = int(datetime.datetime.now(datetime.UTC).timestamp()) + 86400 * 30

    series = {t: fetch_one(t, p1, p2) for t in tickers}
    common_months = sorted(set.intersection(*(set(m.keys()) for m in series.values())))

    if len(tickers) == 1:
        t0 = tickers[0]
        out_data = [[ym, series[t0][ym]] for ym in common_months]
    else:
        out_data = {
            "tickers": tickers,
            "months": common_months,
            "prices": {t: [series[t][ym] for ym in common_months] for t in tickers},
        }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out_data, f)
    print(f"Saved {len(common_months)} aligned months ({common_months[0]} -> {common_months[-1]}) for {tickers} to {args.out}")


if __name__ == "__main__":
    main()
