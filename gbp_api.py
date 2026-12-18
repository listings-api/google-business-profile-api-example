"""Small helpers for the Listings API calls used in this example (Python standard library only)."""
import json
import os
import time
import urllib.error
import urllib.request

BASE = os.environ.get("LISTINGSAPI_BASE", "https://listingsapi.com/api/v4")


def load_env(path=".env"):
    """Read KEY=value lines from .env into os.environ (values already set win)."""
    if not os.path.exists(path):
        return
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def call(method, path, body=None, max_tries=3):
    """One request. On HTTP 429, waits for retry_after_seconds (or Retry-After) and tries again."""
    key = os.environ["LISTINGSAPI_KEY"]
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(1, max_tries + 1):
        req = urllib.request.Request(BASE + path, data=data, method=method, headers={
            "Authorization": f"API {key}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                payload = json.loads(raw or b"{}")
            except ValueError:
                payload = {"raw": raw.decode(errors="replace")[:300]}
            if e.code == 429 and attempt < max_tries:
                wait = payload.get("retry_after_seconds") or e.headers.get("Retry-After") or 5
                time.sleep(float(wait))
                continue
            return e.code, payload
    return 0, {}
