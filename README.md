# Google Business Profile API example: create profiles at scale

Google Business Profile API example code from the Listings API video "Google Business Profile API at scale". It sends one create request per location, saves a result for every store, then checks each listing's status before anyone calls it live.

- **Video:** https://www.youtube.com/watch?v=PENDING_YOUTUBE_ID
- **Write-up:** https://www.listingsapi.com/blog/google-business-profile-api-at-scale
- **API reference:** [Create a GMB listing for a location](https://listingsapi.com/docs/api/connected-accounts-create-gmb-listing) · [Get premium listings for a location](https://listingsapi.com/docs/api/listings-premium-list)

## What's here

| File | What it does |
|---|---|
| `create_loop.sh` | The Bash loop from the video: one `curl` per location, one second apart |
| `create_profiles.py` | The same loop in Python. Writes `results/create-<time>.csv` row by row, so a stopped job shows which requests came back. On HTTP 429 it waits for `retry_after_seconds` |
| `check_status.py` | Reads each location's Google Maps listing: sync status, action required, verification and the live link |
| `gbp_api.py` | The shared request helper (standard library only) |

## Setup

1. Python 3.9 or later. No packages to install.
2. `cp .env.example .env`, then add a Listings API key with Write access and the connected Google account ID for **one** client.
3. `cp locations.example.csv locations.csv`, then list that client's store codes and encoded location IDs.
4. Run `python3 create_profiles.py locations.csv`, then `python3 check_status.py locations.csv`.

Creating a Google profile needs a Google account connected to Listings API, so use a key with Write access. A [day pass](https://listingsapi.com/sandbox) key works for `check_status.py` on sandbox locations.

## Read the results correctly

- `success: true` means Listings API **accepted** the request. Creation is asynchronous, and the documentation warns that an invalid connected account ID can still return success.
- After a timeout, check the listing and the selected account before you send another create. The write may have been accepted even if the response never arrived.
- Mark a profile as live only once `check_status.py` shows a link. When a row says action is required (for example verification), that step belongs to the business owner or an authorized manager.

## Before you run it on real businesses

- **Google's limits:** by default, 300 requests a minute and, separately, 300 location creates a day per project. Check your own project's quota table. See Google's [quota guide](https://developers.google.com/my-business/content/limits).
- **Consent:** Google's [policies](https://developers.google.com/my-business/content/policies) say listing creation must not be automated without the user's prior specific and express consent.
- **Listings API's budget:** every key on an account shares the same minute, hour and day limits. See [rate limits](https://listingsapi.com/docs/rate-limits).
- **No duplicates:** only submit accurate, eligible locations the owner has authorized you to manage, and check for an existing Google profile first.

Never commit `.env` or a real key.
