"""Refresh data/port-traffic.json from IMF PortWatch using Python 3."""
import argparse
import concurrent.futures
import datetime as dt
import json
import urllib.parse
import urllib.request

URL = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query"
PORTS = {"piraeus":"port908","darwin":"port280","gwadar":"port431","hambantota":"port678","vizhinjam":"port2150","chancay":"port2272","lekki":"port2403"}

def query(**args):
    params = urllib.parse.urlencode({"f": "json", **args})
    with urllib.request.urlopen(f"{URL}?{params}", timeout=30) as response:
        result = json.load(response)
    if "error" in result or result.get("exceededTransferLimit"):
        raise RuntimeError(result)
    return result

def timestamp(date):
    return f"TIMESTAMP '{date} 00:00:00'"

def rows(port, start, end):
    result = query(where=f"portid='{port}' AND date >= {timestamp(start)} AND date < {timestamp(end + dt.timedelta(days=1))}",
                   outFields="date,portcalls,portname,country", returnGeometry="false")
    entries = {}
    name, country = None, None
    for feature in result["features"]:
        entry = feature["attributes"]
        raw_date = entry["date"]
        date = dt.date.fromisoformat(raw_date[:10]) if isinstance(raw_date, str) else dt.datetime.fromtimestamp(raw_date / 1000, dt.timezone.utc).date()
        if date in entries:
            raise ValueError(f"Duplicate {port} date {date}")
        entries[date] = entry["portcalls"]
        name, country = entry["portname"], entry["country"]
    return name, country, [entries.get(start + dt.timedelta(days=i)) for i in range(90)]

def score(item, end, prior_end):
    key, port = item
    name, country, recent = rows(port, end - dt.timedelta(days=89), end)
    _, _, baseline = rows(port, prior_end - dt.timedelta(days=89), prior_end)
    counts = [sum(x is not None for x in series) for series in (recent, baseline)]
    totals = [sum(x for x in series if x is not None) for series in (recent, baseline)]
    change = 100 * (totals[0] - totals[1]) / totals[1] if counts == [90, 90] and totals[1] >= 30 else None
    status = "unscored" if change is None else "hot" if change >= 10 else "cold" if change <= -10 else "steady"
    return key, dict(portwatch_id=port, port=name, country=country, recent_calls=totals[0], prior_calls=totals[1],
                     recent_days=counts[0], prior_days=counts[1], yoy_pct=round(change, 2) if change is not None else None, score=status)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end", type=dt.date.fromisoformat, required=True)
    args = parser.parse_args()
    end = args.end
    prior_end = end.replace(year=end.year - 1, day=28 if (end.month,end.day)==(2,29) else end.day)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        ports = dict(pool.map(lambda item: score(item, end, prior_end), PORTS.items()))
    ports.update(tuas={"score":"unscored","reason":"No verified terminal-level series. Singapore aggregate is wider than this asset."},
                 mubarak={"score":"unscored","reason":"No verified asset-level series."})
    ports["ck-ports"] = {"score":"unscored","reason":"Multi-port transaction without one asset-level traffic series."}
    print(json.dumps(dict(source=URL, metric="daily estimated port calls", window_days=90, current_end=str(end),
                          prior_end=str(prior_end), ports=ports), indent=2))

if __name__ == "__main__":
    main()
