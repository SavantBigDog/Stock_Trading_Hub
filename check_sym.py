import requests

API_KEY = 'd48cu59r01qnpsnn7rm0d48cu59r01qnpsnn7rmg'
SYMBOL = 'SYM'

def check_sym():
    print(f"Checking data for {SYMBOL}...")
    
    # 1. Profile2
    url_profile = f"https://finnhub.io/api/v1/stock/profile2?symbol={SYMBOL}&token={API_KEY}"
    profile = requests.get(url_profile).json()
    print("\n--- Profile ---")
    print(f"Name: {profile.get('name')}")
    print(f"Exchange: {profile.get('exchange')}")
    print(f"Market Cap (M): {profile.get('marketCapitalization')}")
    
    # 2. Quote
    url_quote = f"https://finnhub.io/api/v1/quote?symbol={SYMBOL}&token={API_KEY}"
    quote = requests.get(url_quote).json()
    print("\n--- Quote ---")
    print(f"Current Price: {quote.get('c')}")
    
    # 3. Metrics
    url_metrics = f"https://finnhub.io/api/v1/stock/metric?symbol={SYMBOL}&metric=all&token={API_KEY}"
    metrics_data = requests.get(url_metrics).json()
    metrics = metrics_data.get('metric', {})
    print("\n--- Metrics ---")
    print(f"Revenue Growth TTM YoY: {metrics.get('revenueGrowthTTMYoy')}")
    
    # Check Criteria
    print("\n--- Criteria Check ---")
    
    # Price $5 - $100
    price = quote.get('c', 0)
    price_ok = 5 <= price <= 100
    print(f"Price ($5-$100): {price} -> {'PASS' if price_ok else 'FAIL'}")
    
    # Market Cap > 500M
    mkt_cap = profile.get('marketCapitalization', 0)
    cap_ok = mkt_cap > 500
    print(f"Market Cap (> 500M): {mkt_cap} -> {'PASS' if cap_ok else 'FAIL'}")
    
    # Revenue Growth > 10%
    rev_growth = metrics.get('revenueGrowthTTMYoy', 0)
    if rev_growth is None: rev_growth = 0
    growth_ok = rev_growth > 10
    print(f"Rev Growth (> 10%): {rev_growth} -> {'PASS' if growth_ok else 'FAIL'}")
    
    # Exchange
    exchange = profile.get('exchange', '').upper()
    valid_exchanges = ['NEW YORK STOCK EXCHANGE', 'NASDAQ', 'NYSE', 'NASDAQ NMS']
    exchange_ok = any(ex in exchange for ex in valid_exchanges)
    print(f"Exchange (NYSE/NASDAQ): {exchange} -> {'PASS' if exchange_ok else 'FAIL'}")

if __name__ == "__main__":
    check_sym()
