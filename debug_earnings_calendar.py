import requests
import datetime
import time

API_KEY = 'd48cu59r01qnpsnn7rm0d48cu59r01qnpsnn7rmg'
BASE_URL = 'https://finnhub.io/api/v1'

def check_earnings_calendar():
    # Date Range: 11/24/2025 - 11/28/2025
    start_date = "2025-11-24"
    end_date = "2025-11-28"
    
    print(f"Fetching Earnings Calendar for {start_date} to {end_date}...")
    
    url = f"{BASE_URL}/calendar/earnings?from={start_date}&to={end_date}&token={API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
        earnings_list = data.get('earningsCalendar', [])
        
        print(f"Total Earnings Found: {len(earnings_list)}")
        
        # Check for SYM
        sym_entry = next((item for item in earnings_list if item['symbol'] == 'SYM'), None)
        if sym_entry:
            print(f"FOUND SYM in calendar: {sym_entry}")
        else:
            print("SYM NOT FOUND in earnings calendar for this week.")
            
        # Analyze first 5 entries to see why they might fail
        print("\nAnalyzing first 5 entries...")
        for item in earnings_list[:5]:
            symbol = item['symbol']
            print(f"\nChecking {symbol}...")
            check_criteria(symbol)
            time.sleep(1) # Respect rate limit
            
    except Exception as e:
        print(f"Error: {e}")

def check_criteria(symbol):
    try:
        # 1. Profile
        profile = requests.get(f"{BASE_URL}/stock/profile2?symbol={symbol}&token={API_KEY}").json()
        # 2. Quote
        quote = requests.get(f"{BASE_URL}/quote?symbol={symbol}&token={API_KEY}").json()
        # 3. Metrics
        metrics_data = requests.get(f"{BASE_URL}/stock/metric?symbol={symbol}&metric=all&token={API_KEY}").json()
        metrics = metrics_data.get('metric', {})
        
        # Criteria
        price = quote.get('c', 0)
        mkt_cap = profile.get('marketCapitalization', 0)
        rev_growth = metrics.get('revenueGrowthTTMYoy', 0)
        if rev_growth is None: rev_growth = 0
        exchange = profile.get('exchange', '').upper()
        
        print(f"  Price ($5-$100): {price} -> {'PASS' if 5 <= price <= 100 else 'FAIL'}")
        print(f"  Mkt Cap (> 500M): {mkt_cap} -> {'PASS' if mkt_cap > 500 else 'FAIL'}")
        print(f"  Rev Growth (> 10%): {rev_growth} -> {'PASS' if rev_growth > 10 else 'FAIL'}")
        
        valid_exchanges = ['NEW YORK STOCK EXCHANGE', 'NASDAQ', 'NYSE', 'NASDAQ NMS']
        is_listed = any(ex in exchange for ex in valid_exchanges)
        print(f"  Exchange: {exchange} -> {'PASS' if is_listed else 'FAIL'}")
        
    except Exception as e:
        print(f"  Error checking {symbol}: {e}")

if __name__ == "__main__":
    check_earnings_calendar()
