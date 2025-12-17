from screener_logic import StockScreener
import os

def check_cio():
    screener = StockScreener()
    ticker = "CIO"
    
    print(f"Checking {ticker}...")
    
    # 1. Check Exchange by fetching Ticker Details (simulated by checking if it's in the set)
    # We can just fetch it directly to see if it works.
    
    # 2. Fetch Data and Calculate
    df = screener.fetch_candles(ticker)
    if df is not None:
        # Calculate
        res = screener.calculate_indicators(df, sector_info="Unknown")
        print("\n--- RESULTS ---")
        print(f"Score: {res['score']}")
        print(f"Buy Signal: {res['buy_signal']}")
        print(f"Breakout OK: {res['break_ok']}")
        print(f"Bias OK: {res['bias_ok']}")
        print(f"RSI OK: {res['rsi_ok']} (Val: {res['rsi_val']})")
        print(f"Vol OK: {res['vol_ok']}")
        
    else:
        print("Could not fetch data for CIO.")

if __name__ == "__main__":
    check_cio()
