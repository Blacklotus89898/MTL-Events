import os
import requests
import sys
from dotenv import load_dotenv

load_dotenv()  # reads .env at the repo root

def fetch_stm_service_status(api_key):
    """
    Fetches the current STM network service status (état de service).
    """
    url = "https://api.stm.info/pub/od/i3/v2/messages/etatservice"
    
    # The API expects the accept header for JSON, and your personal API key
    headers = {
        "accept": "application/json",
        "apiKey": api_key 
    }

    print("Fetching STM service status...")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        # Automatically raise an exception for 4xx or 5xx status codes
        response.raise_for_status()
        
        # Parse the JSON response
        status_data = response.json()
        return status_data
        
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error occurred: {e}", file=sys.stderr)
        if response.status_code in (401, 403):
            print("Authentication failed. Please check your STM API key.", file=sys.stderr)
        return None
    except requests.exceptions.RequestException as e:
        print(f"A network error occurred: {e}", file=sys.stderr)
        return None

if __name__ == "__main__":
    # Best practice: Pull the API key from your local environment
    STM_API_KEY = os.getenv("STM_API_KEY")
    
    if not STM_API_KEY:
        print("Error: STM_API_KEY environment variable is not set.", file=sys.stderr)
        print("Run: export STM_API_KEY='your_actual_key_here'", file=sys.stderr)
        sys.exit(1)
        
    data = fetch_stm_service_status(STM_API_KEY)
    
    if data:
        print("\n--- STM Service Status ---")
        # Since this returns standard JSON, you can easily traverse the dictionaries/lists.
        # This basic print statement will output the raw parsed JSON structure so you can inspect the keys.
        import json
        print(json.dumps(data, indent=2, ensure_ascii=False))