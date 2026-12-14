"""
Ticketmaster Discovery API source.

Requires a Ticketmaster API key:
1. Register at https://developer.ticketmaster.com/
2. Create an app to get a "Consumer Key" (this is your API key)
3. Set it as an environment variable: TICKETMASTER_API_KEY

Docs: https://developer.ticketmaster.com/products-and-docs/apis/discovery/v2/

Normalizes records into the common event schema:
    title, description, start_datetime, end_datetime, venue_name, address,
    lat, lng, price_text, source, source_url, image_url, raw_id
"""

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()  # reads .env at the repo root

DISCOVERY_URL = "https://app.ticketmaster.com/discovery/v2/events.json"
SOURCE_NAME = "ticketmaster"

CITY = "Montreal"
COUNTRY_CODE = "CA"


def _parse_datetime(value):
    """Ticketmaster returns dates like '2026-06-20T19:00:00' (local time)."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _extract_price_text(record):
    price_ranges = record.get("priceRanges")
    if not price_ranges:
        return None
    pr = price_ranges[0]
    min_price = pr.get("min")
    max_price = pr.get("max")
    currency = pr.get("currency", "")
    if min_price is None and max_price is None:
        return None
    if min_price == max_price:
        return f"{min_price} {currency}".strip()
    return f"{min_price}-{max_price} {currency}".strip()


def _normalize_record(record):
    embedded = record.get("_embedded", {})
    venues = embedded.get("venues", [])
    venue = venues[0] if venues else {}
    location = venue.get("location", {})
    address = venue.get("address", {})

    dates = record.get("dates", {})
    start = (dates.get("start") or {}).get("localDate")
    start_time = (dates.get("start") or {}).get("localTime")
    start_datetime = None
    if start:
        start_datetime = _parse_datetime(
            f"{start}T{start_time}" if start_time else start
        )

    images = record.get("images", [])
    image_url = images[0].get("url") if images else None

    return {
        "title": record.get("name"),
        "description": record.get("info") or record.get("pleaseNote"),
        "start_datetime": start_datetime,
        "end_datetime": None,  # Ticketmaster rarely provides an explicit end time
        "venue_name": venue.get("name"),
        "address": address.get("line1"),
        "lat": location.get("latitude"),
        "lng": location.get("longitude"),
        "price_text": _extract_price_text(record) or "Unknown",
        "source": SOURCE_NAME,
        "source_url": record.get("url"),
        "image_url": image_url,
        "raw_id": record.get("id"),
    }


def fetch(page_limit=5):
    """
    Fetch events in Montreal from Ticketmaster and return a list of
    normalized event dicts. Paginates up to `page_limit` pages.
    """
    api_key = os.environ.get("TICKETMASTER_API_KEY")
    if not api_key:
        raise ValueError("Set the TICKETMASTER_API_KEY environment variable.")
    
    
    all_events = []
    page = 0

    while page < page_limit:
        params = {
            "apikey": api_key,
            "city": CITY,
            "countryCode": COUNTRY_CODE,
            "page": page,
            "size": 100,
        }

        response = requests.get(DISCOVERY_URL, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()

        events = payload.get("_embedded", {}).get("events", [])
        all_events.extend(_normalize_record(e) for e in events)

        total_pages = payload.get("page", {}).get("totalPages", 1)
        page += 1
        if page >= total_pages:
            break

    return all_events


if __name__ == "__main__":
    events = fetch(page_limit=1)
    for e in events[:10]:
        print(e)