from screener_logic import StockScreener
import time

def verify_multisector_logic():
    screener = StockScreener()
    
    # Test 1: Technology + Finance
    print("\n--- Test 1: Technology + Finance ---")
    sectors = ["Technology", "Finance"]
    tickers = screener.get_tickers(sector=sectors, limit=1000) # High limit to capture all
    
    print(f"Total tickers found: {len(tickers)}")
    
    has_tech = "AAPL" in tickers or "MSFT" in tickers
    has_finance = "JPM" in tickers or "BAC" in tickers
    
    if has_tech and has_finance:
        print("SUCCESS: Found both Technology (AAPL/MSFT) and Finance (JPM/BAC).")
    else:
        print(f"FAILURE: Tech: {has_tech}, Finance: {has_finance}")
        print(f"Sample tickers: {tickers[:20]}")

    # Test 2: Single Sector via List
    print("\n--- Test 2: Single Sector List ['Energy'] ---")
    tickers = screener.get_tickers(sector=["Energy"], limit=100)
    if "XOM" in tickers:
        print("SUCCESS: Found XOM in Energy.")
    else:
         print("FAILURE: XOM not found in Energy.")

    # Test 3: "All" with other sectors (should return all)
    print("\n--- Test 3: ['All', 'Technology'] ---")
    # This might return VERY MANY tickers, so check length
    tickers = screener.get_tickers(sector=["All", "Technology"], limit=50)
    print(f"Tickers found (limit 50): {len(tickers)}")
    if len(tickers) == 50:
         print("SUCCESS: Returned limit amount.")

if __name__ == "__main__":
    verify_multisector_logic()
