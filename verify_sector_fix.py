from screener_logic import StockScreener
from sector_manager import SectorManager
import json

def verify():
    print("Verifying Sector Fix...")
    
    # 1. Setup
    ticker = "PLTR" # A ticker likely not in the hardcoded list but has a sector
    
    # Ensure it's not in the hardcoded list (for valid test)
    from sectors import SECTOR_LISTS
    found = False
    for s in SECTOR_LISTS.values():
        if ticker in s:
            found = True
            break
    
    if found:
        print(f"NOTE: {ticker} is in the hardcoded list. Using 'HOOD' instead.")
        ticker = "HOOD"

    print(f"Testing with ticker: {ticker}")

    # 2. Force update sector for this ticker (to ensure it's in DB)
    sm = SectorManager()
    sector = sm.fetch_and_update_sector(ticker)
    print(f"Sector fetched from Polygon: {sector}")
    
    if sector == "Unknown":
        print("!!! TEST FAILED: Could not fetch sector from Polygon. Check API Key.")
        return

    # 3. Run Scan
    screener = StockScreener()
    results, meta = screener.scan([ticker], params={"window": 20}) # Small window for speed
    
    if not results:
        print("!!! TEST FAILED: Scan returned no results (maybe rate limit or no data).")
        return

    result = results[0]
    result_sector = result.get("sector")
    print(f"Scan Result Sector: {result_sector}")
    
    # 4. Assert
    if result_sector == sector:
        print("SUCCESS: Scan result matches fetched sector.")
    else:
        print(f"FAILURE: Scan result sector '{result_sector}' != fetched sector '{sector}'")

if __name__ == "__main__":
    verify()
