import argparse
import datetime
import json
import urllib.request


def fetch_monthly(ticker: str, start_date: str, out_path: str):
    dt = datetime.datetime.strptime(start_date, "%Y-%m-%d").replace(tzinfo=datetime.UTC)
    p1 = int(dt.timestamp())
    p2 = int(datetime.datetime.now(datetime.UTC).timestamp()) + 86400 * 30
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        f"?interval=1mo&period1={p1}&period2={p2}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=15).read())
    result = data["chart"]["result"][0]
    ts = result["timestamp"]
    closes = result["indicators"]["adjclose"][0]["adjclose"]

    pts = []
    seen = set()
    for t, c in zip(ts, closes):
        if c is None:
            continue
        ym = datetime.datetime.fromtimestamp(t, datetime.UTC).strftime("%Y-%m")
        if ym in seen:
            pts[-1] = [ym, round(c, 2)]
        else:
            seen.add(ym)
            pts.append([ym, round(c, 2)])

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(pts, f)
    print(f"Saved {len(pts)} monthly points for {ticker} ({pts[0]} -> {pts[-1]}) to {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticker", required=True, help="Yahoo Finance ticker, e.g. NVDA, AAPL, BTC-USD")
    parser.add_argument("--start", default="2016-01-01", help="Start date YYYY-MM-DD")
    parser.add_argument("--out", default="monthly.json", help="Output JSON path")
    args = parser.parse_args()
    fetch_monthly(args.ticker, args.start, args.out)
