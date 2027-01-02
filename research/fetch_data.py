"""Download Coinbase candles into data/<coin>_<seconds>.csv (public API, no key)."""
import csv, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

COINS = ["BTC", "ETH", "LTC", "XRP", "SOL", "ADA", "LINK", "DOGE", "AVAX", "BCH"]
HERE = os.path.dirname(os.path.abspath(__file__))

def get(coin, gran, a, b):
    iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    url = (f"https://api.exchange.coinbase.com/products/{coin}-USD/candles"
           f"?granularity={gran}&start={iso(a)}&end={iso(b)}")
    for i in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research"})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            err = e
            time.sleep(1 + i)
    raise RuntimeError(f"{url}: {err}")

def fetch(coin, gran):
    now = int(time.time()) // gran * gran
    start = int(datetime(2016, 1, 1, tzinfo=timezone.utc).timestamp())
    rows = {}
    while start < now:
        end = min(start + gran * 299, now)
        for t, lo, hi, op, cl, vol in get(coin, gran, start, end):
            if t < now:                      # drop the unfinished bar
                rows[t] = (t, op, hi, lo, cl, vol)
        start = end + gran
        time.sleep(0.15)
    os.makedirs(f"{HERE}/data", exist_ok=True)
    with open(f"{HERE}/data/{coin}_{gran}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "open", "high", "low", "close", "volume"])
        w.writerows(rows[k] for k in sorted(rows))
    return coin, gran, len(rows), datetime.fromtimestamp(min(rows), timezone.utc).date()

if __name__ == "__main__":
    grans = [int(x) for x in sys.argv[1:]] or [86400, 21600]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(lambda a: fetch(*a), [(c, g) for g in grans for c in COINS]):
            print(*r)
