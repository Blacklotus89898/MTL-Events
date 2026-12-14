import os
import sys
import requests
from google.transit import gtfs_realtime_pb2
from dotenv import load_dotenv

load_dotenv()  # reads .env at the repo root

def fetch_stm_positions(api_key):
    # 1. Initialize the GTFS-RT Protobuf object
    feed = gtfs_realtime_pb2.FeedMessage()

    # 2. Configure the STM API request
    url = "https://api.stm.info/pub/od/gtfs-rt/ic/v2/vehiclePositions"
    headers = {
        "apiKey": api_key
    }

    print(f"Fetching live bus data from {url}...")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # 3. Parse the binary protobuf payload
        feed.ParseFromString(response.content)
        
        # 4. Iterate through the transit entities
        for entity in feed.entity[:10]:  # Just printing the first 10 for testing
            if entity.HasField('vehicle'):
                bus_id = entity.vehicle.vehicle.id
                lat = entity.vehicle.position.latitude
                lon = entity.vehicle.position.longitude
                trip_id = entity.vehicle.trip.trip_id
                
                print(f"Bus [{bus_id}] on Trip [{trip_id}] is at ({lat}, {lon})")
                
    except requests.exceptions.HTTPError as e:
        print(f"API Error: {e}")
        if response.status_code == 429:
            print("Rate limit or quota exceeded.")
        elif response.status_code == 401 or response.status_code == 403:
            print("Check your apiKey.")

if __name__ == "__main__":
    STM_API_KEY = os.getenv("STM_API_KEY")
    if not STM_API_KEY:
        sys.exit("Set STM_API_KEY in .env")
    fetch_stm_positions(STM_API_KEY)