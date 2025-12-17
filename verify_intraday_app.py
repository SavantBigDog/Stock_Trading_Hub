import requests
import json

def verify_intraday():
    url = "http://127.0.0.1:5000/scan"
    payload = {
        "tickers": "INTC",
        "timeframe": "15m"
    }
    
    try:
        print("Sending request to /scan for INTC 15m...")
        response = requests.post(url, json=payload)
        data = response.json()
        
        print("Response:")
        print(json.dumps(data, indent=2))
        
        if len(data) > 0:
            price = data[0]['close']
            print(f"INTC 15m Price: {price}")
            if abs(price - 33.62) < 1.0:
                print("SUCCESS: Price is close to current market price ($33.62).")
            else:
                print("FAILURE: Price is NOT close to current market price.")
        else:
            print("No results returned.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_intraday()
