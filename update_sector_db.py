import os
from screener_logic import StockScreener
from sector_manager import SectorManager
import time

def update_db():
    print("Initializing components...")
    screener = StockScreener()
    manager = SectorManager()
    
    # 1. Fetch all market tickers (using caching logic from screener)
    print("Fetching full market ticker list from Polygon (this may take a moment)...")
    # Using a high limit to get broad coverage, or rely on screener defaults
    tickers = screener._get_all_market_tickers(limit=10000) 
    
    print(f"Total tickers found: {len(tickers)}")
    
    # 2. Iterate and update
    # We will process in chunks to show progress
    updated_count = 0
    new_count = 0
    
    for i, ticker in enumerate(tickers):
        # Optimization: Only fetch if unknown
        current_sector = manager.get_sector(ticker)
        
        if current_sector == "Unknown":
            print(f"[{i+1}/{len(tickers)}] Fetching sector for {ticker}...")
            new_sector = manager.fetch_and_update_sector(ticker)
            if new_sector != "Unknown":
                new_count += 1
                print(f"  -> Found: {new_sector}")
            
            # Rate limit protection (Polygon Free: 5 calls/min? No, usually higher but let's be safe)
            # If paid key, it's fast. If free, we might need a delay.
            # Assuming standard tier, let's just go as fast as possible for now and catch errors.
            # Adding small sleep to be polite
            # time.sleep(0.1) 
        else:
            # print(f"[{i+1}/{len(tickers)}] Skipping {ticker} (Known: {current_sector})")
            pass

    print(f"\nUpdate Complete!")
    print(f"Newly identified sectors: {new_count}")

if __name__ == "__main__":
    update_db()
