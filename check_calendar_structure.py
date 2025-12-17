import requests
import json
from datetime import datetime, timedelta

API_KEY = 'd48cu59r01qnpsnn7rm0d48cu59r01qnpsnn7rmg'
BASE_URL = 'https://finnhub.io/api/v1'

def check_calendar():
    # Get dates for this week
    today = datetime.now()
    from_date = (today - timedelta(days=today.weekday())).strftime('%Y-%m-%d')
    to_date = (today + timedelta(days=6 - today.weekday())).strftime('%Y-%m-%d')
    
    url = f"{BASE_URL}/calendar/earnings?from={from_date}&to={to_date}&token={API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
        
        if 'earningsCalendar' in data and len(data['earningsCalendar']) > 0:
            print("Earnings Calendar Entry Structure:")
            print(json.dumps(data['earningsCalendar'][0], indent=2))
        else:
            print("No earnings found for this week.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_calendar()
