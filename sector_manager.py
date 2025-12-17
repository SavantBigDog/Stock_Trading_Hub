import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

SECTOR_DB_FILE = "sector_db.json"

class SectorManager:
    def __init__(self):
        self.api_key = os.getenv("POLYGON_API_KEY")
        self.db_file = SECTOR_DB_FILE
        self.sectors = self._load_db()

    def _load_db(self):
        if not os.path.exists(self.db_file):
            return {}
        try:
            with open(self.db_file, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading sector DB: {e}")
            return {}

    def _save_db(self):
        try:
            with open(self.db_file, "w") as f:
                json.dump(self.sectors, f, indent=4)
        except Exception as e:
            print(f"Error saving sector DB: {e}")

    def get_sector(self, ticker):
        return self.sectors.get(ticker, "Unknown")

    def fetch_and_update_sector(self, ticker):
        """
        Fetches sector info from Polygon v3 Ticker Details endpoint and updates DB.
        Returns the found sector or "Unknown".
        """
        if not self.api_key:
            print("Missing Polygon API Key")
            return "Unknown"

        url = f"https://api.polygon.io/v3/reference/tickers/{ticker}?apiKey={self.api_key}"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", {})
                
                # Check for standard sector fields
                # Polygon v3 often uses 'sic_description' or 'sic_code' which maps to sectors.
                # Sometimes it has 'market_cap' etc. but let's look for SIC.
                
                # NOTE: Polygon Free Tier might not return all details, but let's try.
                # Standard fields: 'sic_description', 'sic_code'
                
                sector = "Unknown"
                if "sic_description" in results:
                    sector = results["sic_description"] # This is usually granular, e.g. "Electronic Computers"
                    # We might want to map this to broad sectors later, but for now specific is better than Unknown.
                
                # Try to map SIC codes to broad sectors if possible (simplified mapping for now)
                # Or use 'type' if it's an ETF, etc.
                
                # For now, let's store what we find.
                self.sectors[ticker] = sector
                self._save_db()
                return sector
            else:
                print(f"Failed to fetch details for {ticker}: {response.status_code}")
                return "Unknown"

        except Exception as e:
            print(f"Error fetching sector for {ticker}: {e}")
            return "Unknown"

    def bulk_update(self, tickers):
        """
        Updates sectors for a list of tickers if they are missing/Unknown.
        """
        count = 0
        total = len(tickers)
        print(f"Updating sectors for {total} tickers...")
        
        for ticker in tickers:
            if ticker not in self.sectors or self.sectors[ticker] == "Unknown":
                self.fetch_and_update_sector(ticker)
                count += 1
                # Optional: rate limit sleep if needed (Polygon usually handles high rate limits well)
        
        print(f"Updated {count} tickers.")

if __name__ == "__main__":
    # Test
    sm = SectorManager()
    print("AAPL Sector:", sm.get_sector("AAPL"))
    print("Fetching PLTR...", sm.fetch_and_update_sector("PLTR"))
