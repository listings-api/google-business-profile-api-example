"""Check each location's Google listing after the create requests: sync status, action required,
verification and the public link. Only report a profile as live once it has a listingUrl.

Usage: python3 check_status.py locations.csv
"""
import argparse
import csv

from gbp_api import call, load_env

load_env()
ap = argparse.ArgumentParser()
ap.add_argument("csv")
a = ap.parse_args()
print(f"{'store':<12} {'sync status':<18} {'action?':<8} {'verified':<9} live link")
for row in csv.DictReader(open(a.csv)):
    status, body = call("GET", f"/locations/{row['location_id']}/listings/premium")
    if status != 200:
        print(f"{row['store_code']:<12} HTTP {status}: {body}")
        continue
    google = [l for l in (body.get("data") or {}).get("listingsForLocation") or [] if (l.get("site") or {}).get("name") == "Google Maps"]
    if not google:
        print(f"{row['store_code']:<12} no Google Maps listing yet")
        continue
    g = google[0]
    print(f"{row['store_code']:<12} {g.get('syncStatus') or '':<18} {str(g.get('actionRequired')):<8} {str(g.get('verified')):<9} {g.get('listingUrl') or '(not yet)'}")
    if g.get("actionRequired"):
        print(f"{'':<12} -> {g.get('displayStatus')}")
