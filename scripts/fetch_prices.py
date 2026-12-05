#!/usr/bin/env python3
"""Fetch one year of daily closes and dividends for every symbol in data/watchlist.json.

Free source: Yahoo Finance's public chart endpoint (no key). Run by .github/workflows/prices.yml.
Usage: python3 scripts/fetch_prices.py data/watchlist.json data/prices.json
Standard library only. A symbol that fails keeps its previous data if the output file exists.
"""
import http.cookiejar, json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

HOSTS = ["https://query2.finance.yahoo.com", "https://query1.finance.yahoo.com"]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept": "application/json,text/plain,*/*", "Accept-Language": "en-US,en;q=0.9"}
JAR = http.cookiejar.CookieJar()
OPEN = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(JAR))
CRUMB = None


def session():
    """Get Yahoo's consent cookie and crumb, the way a browser does. Without them Yahoo often answers 429."""
    global CRUMB
    for u in ("https://fc.yahoo.com", "https://finance.yahoo.com/quote/SPY"):
        try:
            OPEN.open(urllib.request.Request(u, headers=UA), timeout=15).read(1)
        except Exception as e:
            print(f"note: {u}: {e}")
    try:
        CRUMB = OPEN.open(urllib.request.Request("https://query2.finance.yahoo.com/v1/test/getcrumb", headers=UA), timeout=15).read().decode().strip() or None
    except Exception as e:
        print(f"note: no crumb: {e}")
    print(f"session: {len(JAR)} cookies, crumb {'yes' if CRUMB else 'no'}")


def get(sym):
    last = None
    for attempt in range(2):
        for host in HOSTS:
            url = f"{host}/v8/finance/chart/{urllib.parse.quote(sym)}?range=1y&interval=1d&events=div&includePrePost=false"
            if CRUMB:
                url += "&crumb=" + urllib.parse.quote(CRUMB)
            try:
                with OPEN.open(urllib.request.Request(url, headers=UA), timeout=15) as r:
                    j = json.load(r)
                res = (j.get("chart") or {}).get("result")
                if res:
                    return res[0]
                last = (j.get("chart") or {}).get("error")
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
            except Exception as e:  # network error: try the other host, then back off
                last = str(e)
        time.sleep(3 + attempt * 4)
    raise RuntimeError(f"{sym}: {last}")


def day(ts, offset):
    return datetime.fromtimestamp(ts + offset, tz=timezone.utc).strftime("%Y-%m-%d")


def parse(res):
    m = res["meta"]
    off = m.get("gmtoffset", 0)
    closes = (res.get("indicators", {}).get("quote") or [{}])[0].get("close") or []
    rows, seen = [], set()
    for ts, c in zip(res.get("timestamp") or [], closes):
        if c is None:
            continue
        d = day(ts, off)
        if d in seen:
            rows[-1] = [d, round(c, 4)]
        else:
            rows.append([d, round(c, 4)])
            seen.add(d)
    last = m.get("regularMarketPrice")
    lt = m.get("regularMarketTime")
    if last is not None and lt:
        d = day(lt, off)
        if rows and rows[-1][0] == d:
            rows[-1][1] = round(last, 4)
        elif not rows or d > rows[-1][0]:
            rows.append([d, round(last, 4)])
    divs = sorted([day(v["date"], off), round(v["amount"], 6)] for v in ((res.get("events") or {}).get("dividends") or {}).values())
    return {
        "currency": m.get("currency"),
        "exchange": m.get("fullExchangeName") or m.get("exchangeName"),
        "tz": m.get("exchangeTimezoneName"),
        "last_time": datetime.fromtimestamp(lt, tz=timezone.utc).isoformat(timespec="minutes") if lt else None,
        "closes": rows,
        "divs": divs,
    }


def main(src, out):
    wl = json.load(open(src))
    syms = [it["s"] for g in wl["groups"] for it in g["items"]]
    try:
        old = json.load(open(out)).get("symbols", {})
    except Exception:
        old = {}
    session()
    data, failed = {}, []
    for s in syms:
        try:
            data[s] = parse(get(s))
            print(f"ok   {s:15} {data[s]['currency']:4} {len(data[s]['closes']):4} bars  last {data[s]['closes'][-1]}")
        except Exception as e:
            failed.append(s)
            if len(failed) >= 4 and not data:
                sys.exit("The first four symbols all failed; stopping early.")
            print(f"FAIL {s}: {e}")
            if s in old:
                data[s] = old[s]
        time.sleep(0.4)
    if len(failed) == len(syms):
        sys.exit("Every symbol failed; keeping the old file.")
    doc = {
        "updated": datetime.now(timezone.utc).isoformat(timespec="minutes"),
        "source": "Yahoo Finance chart data (free, delayed), fetched by a GitHub Action",
        "failed": failed,
        "symbols": data,
    }
    with open(out, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    print(f"wrote {out}: {len(data)} symbols, {len(failed)} failed")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/watchlist.json", sys.argv[2] if len(sys.argv) > 2 else "data/prices.json")
