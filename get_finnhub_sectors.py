import requests
import time
from sectors import get_all_tickers

# API Key from app.js
API_KEY = 'd48cu59r01qnpsnn7rm0d48cu59r01qnpsnn7rmg'
BASE_URL = 'https://finnhub.io/api/v1'

def get_unique_sectors():
    tickers = get_all_tickers()
    unique_sectors = set()
    
    print(f"Scanning {len(tickers)} tickers for Finnhub Industries...")
    
    for i, ticker in enumerate(tickers):
        try:
            response = requests.get(f"{BASE_URL}/stock/profile2?symbol={ticker}&token={API_KEY}")
            data = response.json()
            
            if 'finnhubIndustry' in data and data['finnhubIndustry']:
                industry = data['finnhubIndustry']
                if industry not in unique_sectors:
                    unique_sectors.add(industry)
                    print(f"[NEW] {industry} (found in {ticker})")
            
            # Rate limit: Finnhub free tier is ~60 calls/min => 1 sec delay
            time.sleep(1.1)
            
            if i % 10 == 0:
                print(f"Processed {i}/{len(tickers)}...")
                
        except Exception as e:
            print(f"Error fetching {ticker}: {e}")

    print("\n" + "="*30)
    print("UNIQUE FINNHUB SECTORS FOUND:")
    print("="*30)
    for sector in sorted(list(unique_sectors)):
        print(sector)

if __name__ == "__main__":
    get_unique_sectors()
