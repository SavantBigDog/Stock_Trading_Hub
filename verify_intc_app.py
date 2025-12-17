import requests
import json

url = 'http://127.0.0.1:5000/scan'
headers = {'Content-Type': 'application/json'}

def test_intc():
    print(f"\nTesting INTC Daily...")
    data = {'tickers': 'INTC', 'timeframe': '1d'}
    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            res = response.json()
            print(json.dumps(res, indent=2))
        else:
            print(f"Failed: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Error: {e}")

test_intc()
