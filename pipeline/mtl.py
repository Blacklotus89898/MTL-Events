# import requests
# from datetime import datetime
 
# CKAN_BASE_URL = "https://www.donnees.montreal.ca/recherche/api/3/action/datastore_search"
 
# # TODO: replace with the actual resource_id for the events dataset you choose
# RESOURCE_ID = "6decf611-6f11-4f34-bb36-324d804c9bad"

 
# SOURCE_NAME = "donnees_montreal"
 
 
# def _parse_datetime(value):
#     """Try a few common date formats used in open data CSVs/JSON."""
#     if not value:
#         return None
#     for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
#         try:
#             return datetime.strptime(value, fmt)
#         except ValueError:
#             continue
#     return None
 
 
# def _normalize_record(record):
#     """
#     Map a raw CKAN record into the common event schema.
 
#     NOTE: field names below (e.g. "titre", "date_debut") are placeholders —
#     inspect a sample record's keys (print(record)) and adjust the mapping
#     to match the actual dataset's column names.
#     """
#     return {
#         "title": record.get("titre"),
#         "description": record.get("description"),
#         "start_datetime": _parse_datetime(record.get("date_debut")),
#         "end_datetime": _parse_datetime(record.get("date_fin")),
#         "venue_name": record.get("lieu"),
#         "address": record.get("adresse"),
#         "lat": record.get("latitude"),
#         "lng": record.get("longitude"),
#         "price_text": record.get("cout", "Free"),
#         "source": SOURCE_NAME,
#         "source_url": record.get("url_fiche"),
#         "image_url": record.get("image_url"),
#         "raw_id": record.get("_id"),
#     }
 
 
# def fetch(limit=1000):
#     """
#     Fetch events from the configured CKAN resource and return a list of
#     normalized event dicts.
#     """
#     if RESOURCE_ID == "REPLACE_WITH_RESOURCE_ID":
#         raise ValueError(
#             "Set RESOURCE_ID in donnees_quebec.py to a real CKAN resource_id "
#             "before calling fetch()."
#         )
 
#     params = {
#         "resource_id": RESOURCE_ID,
#         "limit": limit,
#     }
 
#     response = requests.get(CKAN_BASE_URL, params=params, timeout=30)
#     response.raise_for_status()
#     payload = response.json()
 
#     if not payload.get("success"):
#         raise RuntimeError(f"CKAN API error: {payload}")
 
#     records = payload["result"]["records"]
#     return [_normalize_record(r) for r in records]
 
 
# if __name__ == "__main__":
#     events = fetch(limit=10)
#     for e in events:
#         print(e)