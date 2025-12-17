import requests
import json

url = 'http://127.0.0.1:5000/scan'
headers = {'Content-Type': 'application/json'}

def test_timeframe(tf):
    print(f"\nTesting Timeframe: {tf}")
    data = {'tickers': 'AAPL', 'timeframe': tf}
    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            res = response.json()
            if res:
                print(f"Success. Close Price: {res[0]['close']}")
            else:
                print("Success but no results (maybe API limit or no data)")
        else:
            print(f"Failed: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Error: {e}")

# Test Daily (should work)
test_timeframe('1d')

# Test 15m (should work if API supports it)
test_timeframe('15m')
