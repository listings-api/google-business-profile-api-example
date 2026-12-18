#!/usr/bin/env bash
# The loop from the video: one create request per location, one second apart.
# Usage: LISTINGSAPI_KEY=... CONNECTED_ACCOUNT_ID=... ./create_loop.sh locations.csv
set -euo pipefail
: "${LISTINGSAPI_KEY:?set LISTINGSAPI_KEY}" "${CONNECTED_ACCOUNT_ID:?set CONNECTED_ACCOUNT_ID}"
CSV="${1:-locations.csv}"
tail -n +2 "$CSV" | while IFS=, read -r STORE LOC; do
  [ -z "$LOC" ] && continue
  echo -n "$STORE "
  curl -s -X POST https://listingsapi.com/api/v4/locations/create/gmb-listing \
    -H "Authorization: API $LISTINGSAPI_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"input\":{\"locationId\":\"$LOC\",\"connectedAccountId\":\"$CONNECTED_ACCOUNT_ID\"}}"
  echo
  sleep 1
done
