from screener_logic import StockScreener
import pandas as pd

def test_logic():
    screener = StockScreener()
    print("Testing Kernel Weights...")
    print(f"Weights shape: {screener.weights.shape}")
    print(f"First 5 weights: {screener.weights[:5]}")
    print(f"Last 5 weights: {screener.weights[-5:]}")
    
    print("\nFetching data for AAPL...")
    df = screener.fetch_candles("AAPL", limit=200)
    
    if df is not None:
        print(f"Data fetched: {len(df)} rows")
        print(df.tail())
        
        print("\nCalculating Indicators...")
        res = screener.calculate_indicators(df)
        print("Result:", res)
    else:
        print("Failed to fetch data.")

if __name__ == "__main__":
    test_logic()
