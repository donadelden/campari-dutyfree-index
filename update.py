#!/usr/bin/env python3
"""Rebuild index.html from prices.json, or add a price first.

  python update.py
  python update.py add FCO 17.50 EUR your_name [--size 1000] [--date 2026-12-24]

Non-EUR exchange rates are saved with each price when it is added.
"""
import argparse, json, math
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import airportsdata

HERE = Path(__file__).parent
PRICES = HERE / "prices.json"
FIELDS = ["airport", "price", "currency", "size_ml", "date", "contributor"]
AIRPORTS = airportsdata.load("IATA")


def clean(row):
    r = {k: str(row[k]).strip() for k in FIELDS}
    r["airport"] = r["airport"].upper()
    r["currency"] = r["currency"].upper()
    if r["airport"] not in AIRPORTS:
        raise ValueError(f"unknown airport code {r['airport']!r}")
    r["price"] = float(r["price"])
    r["size_ml"] = int(r["size_ml"])
    if not (math.isfinite(r["price"]) and r["price"] > 0 and r["size_ml"] > 0):
        raise ValueError("price and size must be positive numbers")
    r["date"] = date.fromisoformat(r["date"]).isoformat()
    for field in ("condition", "promotion"):
        if row.get(field):
            r[field] = str(row[field]).strip()
    if r["currency"] == "EUR":
        r["eur_rate"] = 1.0
        r["eur_rate_date"] = None
    elif "eur_rate" in row or "eur_rate_date" in row:
        if "eur_rate" not in row or "eur_rate_date" not in row:
            raise ValueError("EUR conversion rate and date must be stored together")
        r["eur_rate"] = float(row["eur_rate"])
        r["eur_rate_date"] = date.fromisoformat(str(row["eur_rate_date"])).isoformat()
        if not (math.isfinite(r["eur_rate"]) and r["eur_rate"] > 0):
            raise ValueError("EUR conversion rate must be a positive number")
    return r


def read_rows():
    try:
        entries = json.loads(PRICES.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"prices.json is not valid JSON: {e}")
    rows = []
    for n, row in enumerate(entries, start=1):
        try:
            rows.append(clean(row))
        except (ValueError, KeyError, TypeError) as e:
            raise SystemExit(f"prices.json entry {n}: {e}")
    return rows


def latest_eur_rate(currency):
    query = urlencode({"base": currency, "symbols": "EUR"})
    try:
        with urlopen(f"https://api.frankfurter.dev/v1/latest?{query}", timeout=10) as response:
            data = json.load(response)
    except OSError as e:
        raise SystemExit(f"Could not fetch the latest {currency}-to-EUR exchange rate: {e}") from e
    try:
        rate = float(data["rates"]["EUR"])
        rate_date = date.fromisoformat(data["date"]).isoformat()
    except (KeyError, TypeError, ValueError) as e:
        raise SystemExit(f"Invalid {currency}-to-EUR exchange-rate response") from e
    if not (math.isfinite(rate) and rate > 0):
        raise SystemExit(f"Invalid {currency}-to-EUR exchange rate: {rate!r}")
    return rate, rate_date


def ensure_eur_rates(rows):
    currencies = {
        r["currency"] for r in rows
        if r["currency"] != "EUR" and "eur_rate" not in r
    }
    rates = {currency: latest_eur_rate(currency) for currency in sorted(currencies)}
    for r in rows:
        if r["currency"] in rates:
            r["eur_rate"], r["eur_rate_date"] = rates[r["currency"]]
    return bool(currencies)


def write_rows(rows):
    tmp = PRICES.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(PRICES)


def build():
    rows = read_rows()
    if ensure_eur_rates(rows):
        write_rows(rows)
    latest = {}  # (airport, size) -> newest row; ties go to the later entry
    for r in sorted(rows, key=lambda r: r["date"]):
        latest[r["airport"], r["size_ml"]] = r
    for r in latest.values():
        r["eur_price"] = r["price"] * r["eur_rate"]
    airports = {}
    for (code, _), r in sorted(latest.items()):
        info = AIRPORTS[code]
        a = airports.setdefault(code, {"code": code, "city": info["city"],
                                       "lat": info["lat"], "lon": info["lon"], "prices": []})
        a["prices"].append(r)
    data = json.dumps(list(airports.values())).replace("<", "\\u003c")
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = page.replace("__BUILT__", date.today().isoformat()).replace("__DATA__", data)
    (HERE / "index.html").write_text(page, encoding="utf-8")
    print(f"Built index.html with {len(airports)} airports")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    add = parser.add_subparsers(dest="cmd").add_parser("add")
    for name in ["airport", "price", "currency", "contributor"]:
        add.add_argument(name)
    add.add_argument("--size", dest="size_ml", default=1000)
    add.add_argument("--date", default=date.today().isoformat())
    add.add_argument("--condition")
    add.add_argument("--promotion")
    args = parser.parse_args()
    if args.cmd == "add":
        try:
            row = clean(vars(args))
        except ValueError as e:
            raise SystemExit(str(e))
        rows = read_rows()
        ensure_eur_rates(rows)
        if row["currency"] != "EUR":
            row["eur_rate"], row["eur_rate_date"] = latest_eur_rate(row["currency"])
        rows.append(row)
        write_rows(rows)
    build()


if __name__ == "__main__":
    main()
