import requests
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")

def check_intraday(ticker, multiplier, timespan):
    print(f"\nChecking {ticker} {multiplier}{timespan}...")
    
    # Logic from screener_logic.py
    to_date = datetime.now().strftime('%Y-%m-%d')
    if timespan == 'minute':
        lookback_days = 30
        if multiplier >= 60:
             lookback_days = 120
    elif timespan == 'hour':
        lookback_days = 120
    else:
        lookback_days = 600
        
    from_date = (datetime.now() - timedelta(days=lookback_days)).strftime('%Y-%m-%d')
    
    url = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{from_date}/{to_date}"
    print(f"URL: {url}")
    
    # Current implementation uses sort='asc'
    params = {
        "adjusted": "true",
        "sort": "desc", 
        "apiKey": POLYGON_API_KEY
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if data.get('resultsCount', 0) > 0:
        df = pd.DataFrame(data['results'])
        df = df.rename(columns={'c': 'close', 't': 'timestamp'})
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        print(f"Rows returned: {len(df)}")
        print("First row (Oldest):", df['datetime'].iloc[0], df['close'].iloc[0])
        print("Last row (Newest):", df['datetime'].iloc[-1], df['close'].iloc[-1])
        
        # Check if last row is recent (today)
        last_date = df['datetime'].iloc[-1]
        if (datetime.now() - last_date).days > 1:
            print("WARNING: Data is stale! Last candle is older than 1 day.")
        else:
            print("Data looks fresh.")
    else:
        print("No results found.")

# Check 15m (User reported issue)
check_intraday("INTC", 15, "minute")

# Check 1m (Likely to hit limit)
check_intraday("INTC", 1, "minute")
