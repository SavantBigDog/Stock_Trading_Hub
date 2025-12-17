import requests
import json

def verify_sector_scan():
    url = "http://127.0.0.1:5000/scan"
    
    # Test 1: Technology + NASDAQ (Should include AAPL, MSFT)
    print("\n--- Test 1: Technology + NASDAQ ---")
    payload = {"sector": "Technology", "exchange": "NASDAQ", "limit": 10}
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        tickers = [d['symbol'] for d in data]
        print(f"Tickers found: {tickers}")
        if "AAPL" in tickers and "MSFT" in tickers:
            print("SUCCESS: Found AAPL and MSFT.")
        else:
            print("FAILURE: Did not find AAPL/MSFT.")
            
        if "IBM" in tickers: # IBM is NYSE
            print("FAILURE: Found IBM (NYSE) in NASDAQ scan.")
        else:
            print("SUCCESS: Did not find IBM (NYSE).")
            
    except Exception as e:
        print(f"Error: {e}")

    # Test 2: Technology + NYSE (Should include IBM, ORCL)
    print("\n--- Test 2: Technology + NYSE ---")
    payload = {"sector": "Technology", "exchange": "NYSE", "limit": 10}
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        tickers = [d['symbol'] for d in data]
        print(f"Tickers found: {tickers}")
        if "IBM" in tickers or "ORCL" in tickers:
             print("SUCCESS: Found IBM or ORCL.")
        else:
             print("FAILURE: Did not find IBM/ORCL.")
             
        if "AAPL" in tickers:
            print("FAILURE: Found AAPL (NASDAQ) in NYSE scan.")
        else:
            print("SUCCESS: Did not find AAPL (NASDAQ).")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_sector_scan()
