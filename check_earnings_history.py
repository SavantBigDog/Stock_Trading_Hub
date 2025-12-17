import requests
import json

API_KEY = 'd48cu59r01qnpsnn7rm0d48cu59r01qnpsnn7rmg'
BASE_URL = 'https://finnhub.io/api/v1'

def check_earnings(symbol):
    url = f"{BASE_URL}/stock/earnings?symbol={symbol}&token={API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
        
        print(f"Earnings History for {symbol}:")
        # Print first 5 entries to see structure and order
        print(json.dumps(data[:5], indent=2))
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_earnings("MRVL") # User mentioned MRVL had 3 beats
    check_earnings("OKTA") # User mentioned OKTA had 4 beats
