import requests
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")

def fetch_candles(ticker, multiplier=1, timespan='day', limit=300):
    to_date = datetime.now().strftime('%Y-%m-%d')
    
    # Logic from screener_logic.py
    if timespan == 'minute':
        lookback_days = 30
        if multiplier >= 60:
             lookback_days = 120
    elif timespan == 'hour':
        lookback_days = 120
    else:
        lookback_days = limit * 2 # Daily (600 days)
        
    from_date = (datetime.now() - timedelta(days=lookback_days)).strftime('%Y-%m-%d')
    
    url = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{from_date}/{to_date}"
    print(f"URL: {url}")
    
    params = {
        "adjusted": "true",
        "sort": "asc",
        "apiKey": POLYGON_API_KEY
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if data.get('resultsCount', 0) > 0:
        df = pd.DataFrame(data['results'])
        df = df.rename(columns={'c': 'close', 'h': 'high', 'l': 'low', 'o': 'open', 'v': 'volume', 't': 'timestamp'})
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        df = df.sort_values('timestamp').reset_index(drop=True)
        return df
    else:
        print(f"No results: {data}")
        return None

print("Fetching INTC Daily...")
df = fetch_candles("INTC", 1, 'day')
if df is not None:
    print("First 3 rows:")
    print(df[['datetime', 'close']].head(3))
    print("\nLast 3 rows:")
    print(df[['datetime', 'close']].tail(3))
    print(f"\nTotal rows: {len(df)}")
    
    # Find rows where close is near 41.58
    target = 41.58
    matches = df[abs(df['close'] - target) < 0.1]
    if not matches.empty:
        print(f"\nFound matches for {target}:")
        print(matches[['datetime', 'close']])
    else:
        print(f"\nNo matches for {target}")
        
    # Check May 2025
    # print("\nMay 2025 Data:")
    # may_data = df[(df['datetime'] >= '2025-05-01') & (df['datetime'] <= '2025-05-31')]
    # print(may_data[['datetime', 'close']].head())

def check_all_tickers():
    tickers = ["AAPL", "MSFT", "NVDA", "AMD", "GOOGL", "META", "TSLA", "AVGO", "ADBE", "INTC"]
    print("\nChecking all tickers for price ~41.58...")
    for t in tickers:
        df = fetch_candles(t, 1, 'day')
        if df is not None:
            last_close = df['close'].iloc[-1]
            print(f"{t}: {last_close}")
            if abs(last_close - 41.58) < 1.0:
                print(f"MATCH FOUND: {t} is {last_close}")

check_all_tickers()
