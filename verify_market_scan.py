from screener_logic import StockScreener
from sectors import get_all_tickers

def verify_market_scan():
    screener = StockScreener()
    
    # 1. Fetch curated tickers
    curated = set(get_all_tickers())
    print(f"Curated Universe Size: {len(curated)}")
    
    # 2. Fetch Market tickers (Limit 50 to be fast, but different source)
    # We pass "Market" as the sector
    print("\nRequesting 'Market' scan tickets (Limit 50)...")
    market_tickers = screener.get_tickers(sector="Market", limit=50)
    
    print(f"Fetched {len(market_tickers)} tickers.")
    print(f"First 10: {market_tickers[:10]}")
    
    # 3. Check for uniqueness
    new_tickers = [t for t in market_tickers if t not in curated]
    print(f"\nTickers NOT in curated list: {len(new_tickers)}")
    print(f"Examples: {new_tickers[:10]}")
    
    if len(new_tickers) > 0:
        print("\nSUCCESS: Market Scan is finding new stocks!")
    else:
        print("\nWARNING: Only found curated stocks (or Polygon returned overlapping top stocks).")

if __name__ == "__main__":
    verify_market_scan()
