import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")

def check_finnhub_api():
    # Check stock/symbol
    url = f"https://finnhub.io/api/v1/stock/symbol?exchange=US&token={FINNHUB_API_KEY}"
    
    print(f"Querying {url}...")
    try:
        response = requests.get(url)
        data = response.json()
        
        if len(data) > 0:
            print(f"Found {len(data)} tickers.")
            print("Sample Ticker Data:")
            print(json.dumps(data[0], indent=2))
            
            # Check for sector
            first = data[0]
            print(f"\nKeys: {first.keys()}")
            
        else:
            print("No results found.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_finnhub_api()
