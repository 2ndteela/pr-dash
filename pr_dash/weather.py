"""Turning a place name, zip code or 'lat,lon' into coordinates via Open-Meteo geocoding."""
import json
import re
import sys
import urllib.parse
import urllib.request

from .config import GEO_CACHE
from .util import write_private


def resolve_latlon(where):
    """'lat,lon' passes through; anything else is geocoded (and cached in GEO_CACHE). Returns 'lat,lon' or ''."""
    if re.fullmatch(r"\s*-?\d+(\.\d+)?\s*,\s*-?\d+(\.\d+)?\s*", where):
        return where.replace(" ", "")
    key = " ".join(where.lower().split())
    try:
        cache = json.loads(GEO_CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    hit = cache.get(key) if isinstance(cache, dict) else None
    if isinstance(hit, str) and re.fullmatch(r"-?\d+\.\d+,-?\d+\.\d+", hit):
        return hit
    latlon = geocode(where)
    if latlon:
        write_private(GEO_CACHE, json.dumps({**(cache if isinstance(cache, dict) else {}), key: latlon}))
    return latlon

def geocode(where):
    """Open-Meteo lookup of a place name or US zip. Returns 'lat,lon' or ''."""
    zip_code = re.fullmatch(r"\s*(\d{5})(-\d{4})?\s*", where)
    if zip_code:
        name, qual = zip_code[1], ""
        params = {"name": name, "count": 1, "format": "json", "countryCode": "US"}
    else:
        name, _, qual = (x.strip() for x in where.partition(","))
        params = {"name": name, "count": 10, "format": "json"}
    url = "https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            results = json.load(r).get("results") or []
    except Exception as e:
        print(f"weather: geocoding failed ({e}); falling back to browser location", file=sys.stderr)
        return ""
    if qual:
        q = qual.lower()
        results = [x for x in results if q in {str(x.get(k, "")).lower() for k in ("admin1", "country", "country_code")}
                   or q == "".join(w[0] for w in str(x.get("admin1", "")).split()).lower()] or results
    if not results:
        print(f"weather: no match for {where!r}; falling back to browser location", file=sys.stderr)
        return ""
    hit = results[0]
    print(f"weather: {hit['name']}, {hit.get('admin1', hit.get('country', ''))} ({hit['latitude']:.2f},{hit['longitude']:.2f})", file=sys.stderr)
    return f"{hit['latitude']:.2f},{hit['longitude']:.2f}"
