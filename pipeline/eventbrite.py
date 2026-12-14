# """
# Eventbrite source.

# Requires an Eventbrite API private token:
# 1. Create an account at https://www.eventbrite.com/platform/
# 2. Get your "Private Token" from your account's API keys page
# 3. Set it as an environment variable: EVENTBRITE_TOKEN

# NOTE: Eventbrite's public event search endpoint
# (/v3/events/search/) has historically had restricted access for
# organization-scoped tokens. If you hit a 403/permission error, you may need
# to fall back to Eventbrite's "organizations" endpoints for events you/your
# org own, or revisit their current API docs for the search endpoint's
# availability. This script assumes /v3/events/search/ is usable.

# Normalizes records into the common event schema:
#     title, description, start_datetime, end_datetime, venue_name, address,
#     lat, lng, price_text, source, source_url, image_url, raw_id
# """

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()  # reads .env at the repo root

EVENTBRITE_SEARCH_URL = "https://www.eventbriteapi.com/v3/events/search/"
SOURCE_NAME = "eventbrite"

# Montreal coordinates, used to search within a radius
MONTREAL_LAT = 45.5019
MONTREAL_LNG = -73.5674
SEARCH_RADIUS_KM = 25


def _parse_datetime(value):
    """Eventbrite returns ISO 8601 datetimes, e.g. '2026-06-20T19:00:00'."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _normalize_record(record):
    venue = record.get("venue") or {}
    address = venue.get("address") or {}

    # Eventbrite's free-text ticket pricing isn't always in the search
    # response; "is_free" gives a reliable signal at minimum.
    if record.get("is_free"):
        price_text = "Free"
    else:
        price_text = "Paid"  # refine later via pricing.py / ticket classes endpoint

    return {
        "title": (record.get("name") or {}).get("text"),
        "description": (record.get("description") or {}).get("text"),
        "start_datetime": _parse_datetime((record.get("start") or {}).get("local")),
        "end_datetime": _parse_datetime((record.get("end") or {}).get("local")),
        "venue_name": venue.get("name"),
        "address": address.get("localized_address_display"),
        "lat": venue.get("latitude"),
        "lng": venue.get("longitude"),
        "price_text": price_text,
        "source": SOURCE_NAME,
        "source_url": record.get("url"),
        "image_url": (record.get("logo") or {}).get("url"),
        "raw_id": record.get("id"),
    }


def fetch(page_limit=5):
    """
    Fetch events near Montreal from Eventbrite and return a list of
    normalized event dicts. Paginates up to `page_limit` pages.
    """
    token = os.environ.get("EVENTBRITE_TOKEN")
    if not token:
        raise ValueError("Set the EVENTBRITE_TOKEN environment variable.")

    headers = {"Authorization": f"Bearer {token}"}
    all_events = []
    page = 1

    while page <= page_limit:
        params = {
            "location.latitude": MONTREAL_LAT,
            "location.longitude": MONTREAL_LNG,
            "location.within": f"{SEARCH_RADIUS_KM}km",
            "expand": "venue",
            "page": page,
        }

        response = requests.get(
            EVENTBRITE_SEARCH_URL, headers=headers, params=params, timeout=30
        )
        response.raise_for_status()
        payload = response.json()

        events = payload.get("events", [])
        all_events.extend(_normalize_record(e) for e in events)

        pagination = payload.get("pagination", {})
        if not pagination.get("has_more_items"):
            break
        page += 1

    return all_events


if __name__ == "__main__":
    events = fetch(page_limit=1)
    for e in events[:10]:
        print(e)

# Gemini: below
# import os
# import requests
# import sys

# def fetch_eventbrite_events(private_token):
#     base_url = "https://www.eventbriteapi.com/v3"
    
#     headers = {
#         "Authorization": f"Bearer {private_token}",
#         "Content-Type": "application/json"
#     }

#     # 1. Fetch your Organization ID
#     print("Fetching organization details...")
#     try:
#         org_resp = requests.get(f"{base_url}/users/me/organizations/", headers=headers, timeout=10)
#         org_resp.raise_for_status()
#     except requests.exceptions.HTTPError as e:
#         print(f"Failed to authenticate or fetch organizations. Check your token. Error: {e}", file=sys.stderr)
#         return

#     orgs_data = org_resp.json().get("organizations", [])
#     if not orgs_data:
#         print("No organizations found for this account.", file=sys.stderr)
#         return

#     # Typically, you just want the first/primary organization
#     org_id = orgs_data[0]["id"]
#     org_name = orgs_data[0]["name"]
#     print(f"Found Organization: {org_name} (ID: {org_id})")

#     # 2. Fetch the Events for that Organization
#     print(f"Fetching events for organization {org_id}...")
#     events_url = f"{base_url}/organizations/{org_id}/events/"
    
#     all_events = []
#     has_more_items = True
#     continuation_token = None

#     while has_more_items:
#         params = {}
#         if continuation_token:
#             params['continuation'] = continuation_token

#         try:
#             events_resp = requests.get(events_url, headers=headers, params=params, timeout=10)
#             events_resp.raise_for_status()
            
#             data = events_resp.json()
#             events = data.get("events", [])
#             all_events.extend(events)
            
#             # Eventbrite handles pagination via a 'pagination' block
#             pagination = data.get("pagination", {})
#             has_more_items = pagination.get("has_more_items", False)
#             continuation_token = pagination.get("continuation")
            
#         except requests.exceptions.RequestException as e:
#             print(f"An error occurred while fetching events: {e}", file=sys.stderr)
#             break

#     # 3. Process and display the results
#     print(f"\nSuccessfully retrieved {len(all_events)} events!")
#     for event in all_events:
#         event_id = event.get("id")
        
#         # Eventbrite stores text fields in a nested dictionary containing 'text' and 'html'
#         event_name = event.get("name", {}).get("text", "Unnamed Event")
#         status = event.get("status", "Unknown")
#         start_date = event.get("start", {}).get("local", "Unknown Date")
        
#         print(f"[{event_id}] {event_name} | Status: {status} | Start: {start_date}")

#     return all_events

# if __name__ == "__main__":
#     # Retrieve the token from an environment variable for security
#     TOKEN = os.getenv("EVENTBRITE_PRIVATE_TOKEN")
#     TOKEN = os.getenv("EVENTBRITE_TOKEN")
    
#     if not TOKEN:
#         print("Error: EVENTBRITE_PRIVATE_TOKEN environment variable is not set.", file=sys.stderr)
#         print("Run: export EVENTBRITE_PRIVATE_TOKEN='your_token_here'")
#         sys.exit(1)
        
#     fetch_eventbrite_events(TOKEN)

# import requests

# TOKEN = os.getenv("EVENTBRITE_TOKEN")
# r = requests.get(
#     "https://www.eventbriteapi.com/v3/events/",
#     headers={"Authorization": f"Bearer {TOKEN}"}
# )

# print(r.status_code)
# print(r.text[:500])