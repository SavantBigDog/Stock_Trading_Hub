
import os
import requests
from dotenv import load_dotenv
import json

load_dotenv()

API_KEY = os.getenv("POLYGON_API_KEY")

def check_polygon_ticker_details(ticker):
    print(f"Checking Snapshot...")
    url = f"https://api.polygon.io/v2/snapshot/locale/us/markets/stocks/tickers?apiKey={API_KEY}"
    try:
        r = requests.get(url)
        data = r.json()
        # Print only first result to avoid spam
        if "tickers" in data:
            print(json.dumps(data["tickers"][0], indent=2))
        else:
            print(json.dumps(data, indent=2))
    except Exception as e:
        print(e)

if __name__ == "__main__":
    check_polygon_ticker_details("ANY")
