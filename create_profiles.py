"""Create a Google Business Profile for each location in a CSV, one request per location.

Saves one result row per store in results/create-<timestamp>.csv, so a stopped job shows exactly
which requests came back. success: true means Listings API ACCEPTED the request; creation is
asynchronous, so run check_status.py before telling anyone a profile is live.

Usage: python3 create_profiles.py locations.csv [--pause 1]
"""
import argparse
import csv
import datetime
import os
import time

from gbp_api import call, load_env

load_env()
ap = argparse.ArgumentParser()
ap.add_argument("csv")
ap.add_argument("--pause", type=float, default=1.0, help="seconds between requests")
a = ap.parse_args()
account = os.environ["CONNECTED_ACCOUNT_ID"]  # one Google connection = one client; split mixed files by client first

os.makedirs("results", exist_ok=True)
out_path = f"results/create-{datetime.datetime.now():%Y%m%d-%H%M%S}.csv"
with open(a.csv) as f, open(out_path, "w", newline="") as out:
    w = csv.writer(out)
    w.writerow(["store_code", "location_id", "http_status", "accepted", "errors", "sent_at"])
    for row in csv.DictReader(f):
        sent = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        status, body = call("POST", "/locations/create/gmb-listing",
                            {"input": {"locationId": row["location_id"], "connectedAccountId": account}})
        res = ((body or {}).get("data") or {}).get("createGmbListingForLocation") or {}
        accepted = status == 200 and res.get("success") is True
        w.writerow([row["store_code"], row["location_id"], status, accepted, res.get("errors") or body.get("error") or "", sent])
        out.flush()  # every store is saved as soon as its response arrives
        print(f"{row['store_code']}: {'accepted' if accepted else 'NOT accepted'} (HTTP {status})")
        time.sleep(a.pause)
print("saved", out_path, "- next: python3 check_status.py", a.csv)
