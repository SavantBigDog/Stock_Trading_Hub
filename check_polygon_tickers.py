import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")

def check_tickers_api():
    # Check v3/reference/tickers
    url = "https://api.polygon.io/v3/reference/tickers"
    params = {
        "market": "stocks",
        "active": "true",
        "limit": 10,
        "apiKey": POLYGON_API_KEY
    }
    
    print(f"Querying {url}...")
    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        if "results" in data:
            print(f"Found {len(data['results'])} tickers.")
            print("Sample Ticker Data:")
            print(json.dumps(data['results'][0], indent=2))
            
            # Check if 'primary_exchange' or 'sector' is available
            first = data['results'][0]
            print("\nMetadata Check:")
            print(f"Exchange: {first.get('primary_exchange')}")
            print(f"Type: {first.get('type')}")
            # Polygon v3 tickers usually don't have sector directly.
            # We might need to check Ticker Details v3 or Ticker Types.
            
        else:
            print("No results found or error.")
            print(data)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_tickers_api()
