import os
import numpy as np
import pandas as pd
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from sectors import SECTOR_LISTS, get_all_tickers
from notifications import NotificationManager
from sector_manager import SectorManager

load_dotenv()

# Removed global API key constants to allow dynamic reloading
# POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")
# FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")


class StockScreener:
    def __init__(self):
        self.window = 100
        self.sigma = 0.5
        self.mult = 2.0
        self.forecast = 0
        self.rsi_len = 14
        self.rsi_bull = 55
        self.rsi_bear = 45
        self.vol_len = 20
        self.vol_mult = 1.5

        # Precompute Kernel Weights
        self.weights = self._compute_kernel_weights()

        # Cache for exchange tickers to avoid repeated API calls
        self.exchange_cache = {}

        # Initialize Notification Manager
        # Initialize Notification Manager
        self.notifier = NotificationManager()
        
        # Initialize Sector Manager
        self.sector_manager = SectorManager()

    def get_tickers(self, sector="All", exchange="Any", limit=50):
        # 1. Get Candidate Tickers
        candidates = set()

        # Normalize input to list
        # Normalize input to list
        if isinstance(sector, str):
            if sector == "All":
                sectors_to_scan = ["All"]
            else:
                sectors_to_scan = [sector]
        elif isinstance(sector, list):
            # Flatten and ensure strings to avoid unhashable type error
            sectors_to_scan = []
            for s in sector:
                if isinstance(s, list):
                    # Handle potential nested list
                    for sub in s:
                        sectors_to_scan.append(str(sub))
                else:
                    sectors_to_scan.append(str(s))
        else:
            # Fallback
            sectors_to_scan = ["All"]

        # Check for "Market" (True Market Scan)
        if "Market" in sectors_to_scan:
            # If Exchange is "Any", user now wants NYSE + NASDAQ Only (exclude OTC/AMEX)
            if exchange == "Any":
                print("DEBUG: Market Scan with Any Exchange -> Fetching NYSE + NASDAQ")
                nyse = self._get_tickers_by_exchange("XNYS")
                nasdaq = self._get_tickers_by_exchange("XNAS")
                combined = list(nyse.union(nasdaq))
                # Shuffle or Sort? API returns are sorted. Union might not be.
                # Let's sort to be deterministic
                combined.sort()
                return combined[:limit]
            elif exchange == "NYSE":
                 return list(self._get_tickers_by_exchange("XNYS"))[:limit]
            elif exchange == "NASDAQ":
                 return list(self._get_tickers_by_exchange("XNAS"))[:limit]
            else:
                 # Fallback to full market if something else
                 return self._get_all_market_tickers(limit=limit)

        # Check for "All" in the list
        if "All" in sectors_to_scan:
            candidates = set(get_all_tickers())
        else:
            for s in sectors_to_scan:
                if s in SECTOR_LISTS:
                    candidates.update(SECTOR_LISTS[s])

        candidates = list(candidates)

        # 2. Filter by Exchange (for Sector Scans)
        # If "Any", we technically should filter for NYSE+NASDAQ too, but curated list is safe.
        # But for correctness, let's implement the filter if user wants "Any" == "NYSE+NASDAQ"
        if exchange == "Any":
             # Optional: Enforce NYSE+NASDAQ on curated list?
             # For now, let's just leave curated list as is, since it contains major stocks.
             # If user explicitly selects NYSE or NASDAQ, we filter.
             pass 
        elif exchange != "Any":
            exchange_code = "XNYS" if exchange == "NYSE" else "XNAS"
            valid_tickers = self._get_tickers_by_exchange(exchange_code)
            candidates = [t for t in candidates if t in valid_tickers]

        # 3. Apply Limit
        return candidates[:limit]

    def _get_all_market_tickers(self, limit=1000):
        """
        Fetches ALL active stock tickers from Polygon (paginated).
        """
        cache_key = "ALL_MARKET"
        if cache_key in self.exchange_cache:
            all_tickers = list(self.exchange_cache[cache_key])
            return all_tickers[:limit]

        print("Fetching full market ticker list from Polygon...")
        url = "https://api.polygon.io/v3/reference/tickers"
        params = {
            "market": "stocks",
            "active": "true",
            "limit": 1000,
            "apiKey": os.getenv("POLYGON_API_KEY")
        }
        
        all_tickers = []
        
        try:
            while url:
                response = requests.get(url, params=params)
                data = response.json()
                
                if "results" in data:
                    for item in data['results']:
                        all_tickers.append(item['ticker'])
                
                # Check soft limit for fetching logic (don't fetch 20k if user only wants 500)
                # But typically "Market Scan" implies we want a large pool to filter from.
                # However, to save time if limit is small, maybe stop?
                # For "Market Scan", user likely wants to scan ALL valid stocks. 
                # Calculating limit * safety_factor might be good, but let's fetch all for now and cache.
                
                url = data.get("next_url")
                if url:
                    if "apiKey" not in url:
                        url += f"&apiKey={os.getenv('POLYGON_API_KEY')}"
                    params = {}
                else:
                    break
            
            print(f"Fetched {len(all_tickers)} total tickers.")
            self.exchange_cache[cache_key] = set(all_tickers) # Cache as set
            return all_tickers[:limit]
            
        except Exception as e:
            print(f"Error fetching market tickers: {e}")
            return []

    def _get_tickers_by_exchange(self, exchange_code):
        if exchange_code in self.exchange_cache:
            return self.exchange_cache[exchange_code]

        url = "https://api.polygon.io/v3/reference/tickers"
        params = {
            "exchange": exchange_code,
            "market": "stocks",
            "active": "true",
            "limit": 1000,
            "apiKey": os.getenv("POLYGON_API_KEY"),
        }

        all_tickers = set()

        try:
            while url:
                response = requests.get(url, params=params)
                data = response.json()

                if "results" in data:
                    for item in data["results"]:
                        all_tickers.add(item["ticker"])

                # Pagination
                url = data.get("next_url")
                if url:
                    # next_url already contains params (except apiKey sometimes?)
                    # Polygon next_url usually has everything.
                    # We need to ensure apiKey is there.
                    if "apiKey" not in url:
                        url += f"&apiKey={os.getenv('POLYGON_API_KEY')}"
                    params = {}  # Clear params as they are in url
                else:
                    break

            self.exchange_cache[exchange_code] = all_tickers
            return all_tickers

        except Exception as e:
            print(f"Error fetching exchange tickers: {e}")

        return set()

    def _compute_kernel_weights(self):
        # Replicating Pine Script Kernel Logic
        win = self.window
        sigma = self.sigma
        l = win  # In Pine: kernel_matrix(xtrain, xtrain, winUse) -> l=winUse

        xtrain = np.arange(win).reshape(-1, 1)
        xtest = np.arange(win + self.forecast).reshape(-1, 1)

        # Kernel Matrix Ktrain (win x win)
        # Using broadcasting for efficiency
        # K[i, j] = rbf(xtrain[i], xtrain[j], l)
        diff_train = xtrain - xtrain.T
        Ktrain = np.exp(-(diff_train**2) / (2.0 * l**2))

        # Regularization
        s = (sigma**2) * np.eye(win)
        Ktrain_reg = Ktrain + s

        # Inverse
        K_inv = np.linalg.pinv(Ktrain_reg)

        # K_star (win x (win+forecast))
        # K_star[i, j] = rbf(xtrain[i], xtest[j], l)
        diff_test = xtrain - xtest.T
        K_star = np.exp(-(diff_test**2) / (2.0 * l**2))

        # Weights: last row of (K_star.T @ K_inv)
        # Shape: (win+forecast, win)
        weights_matrix = K_star.T @ K_inv

        # We only need the weights for the last predicted point (current bar)
        # which corresponds to the last row of weights_matrix
        return weights_matrix[-1, :]

    def fetch_candles(self, ticker, multiplier=1, timespan="day", limit=300):
        # Using Polygon.io for historical data
        # Calculate start date (approx 2 years ago to be safe, or just limit)
        # Polygon aggregates endpoint: /v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{from}/{to}

        to_date = datetime.now().strftime("%Y-%m-%d")

        # Adjust lookback based on timespan
        if timespan == "minute":
            # For minutes, we need limit * multiplier minutes back
            # But to be safe and account for weekends/market hours, let's multiply by a factor
            # 300 candles * 15 mins = 4500 mins = 75 hours = ~3 days.
            # Let's go back 30 days for minute data to be safe.
            lookback_days = 30
            if multiplier >= 60:  # Hourly or more
                lookback_days = 120
        elif timespan == "hour":
            lookback_days = 120
        else:
            lookback_days = limit * 2  # Daily
        from_date = (datetime.now() - timedelta(days=lookback_days)).strftime(
            "%Y-%m-%d"
        )

        url = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{from_date}/{to_date}"

        params = {"adjusted": "true", "sort": "desc", "apiKey": os.getenv("POLYGON_API_KEY")}

        try:
            response = requests.get(url, params=params)
            
            # Debug: Check for Rate Limit explicitly
            if response.status_code == 429:
                print(f"!!! RATE LIMIT HIT for {ticker} !!! Check your API Key plan.")
                return None
                
            data = response.json()

            if data.get("resultsCount", 0) > 0:
                df = pd.DataFrame(data["results"])
                df = df.rename(
                    columns={
                        "c": "close",
                        "h": "high",
                        "l": "low",
                        "o": "open",
                        "v": "volume",
                        "t": "timestamp",
                    }
                )
                # API returns desc, so we must sort asc for calculations
                df = df.sort_values("timestamp").reset_index(drop=True)
                return df
            else:
                # Only print error if it's not just "status OK but no results" (which happens for some tickers)
                if data.get("status") != "OK":
                    print(f"Error fetching {ticker}: {data}")
                return None
        except Exception as e:
            print(f"Exception fetching {ticker}: {e}")
            return None

    def _calculate_vwap(self, df):
        # Anchor to start of current day
        try:
            last_timestamp = df["timestamp"].iloc[-1]  # ms
            last_date = datetime.fromtimestamp(last_timestamp / 1000).date()

            # Vectorized approach to filter for same day
            dates = pd.to_datetime(df["timestamp"], unit="ms").dt.date
            day_df = df[dates == last_date]

            if len(day_df) == 0:
                return 0

            # VWAP = sum(price * vol) / sum(vol)
            # Using (high + low + close) / 3 as typical price
            typical_price = (day_df["high"] + day_df["low"] + day_df["close"]) / 3
            vwap = (typical_price * day_df["volume"]).sum() / day_df["volume"].sum()
            return vwap
        except Exception as e:
            print(f"Error calculating VWAP: {e}")
            return 0

    def calculate_indicators(self, df, sector_info=None):
        if df is None or len(df) < self.window + 50:  # Need enough data
            return None

        # Ensure we have enough data
        closes = df["close"].values
        volumes = df["volume"].values

        # 1. ML-MA Calculation
        src_window = closes[-self.window :]
        mean = np.mean(src_window)

        dotprod = np.sum(self.weights * (src_window - mean))
        out = dotprod + mean

        # Calculate MAE (Mean Absolute Error)
        out_series = []
        calc_indices = range(len(df) - self.window - 5, len(df))

        for j in calc_indices:
            w_start = j - self.window + 1
            w_end = j + 1
            window_slice = closes[w_start:w_end]

            if len(window_slice) != self.window:
                out_series.append(np.nan)
                continue

            w_mean = np.mean(window_slice)
            w_dotprod = np.sum(self.weights * (window_slice - w_mean))
            out_val = w_dotprod + w_mean
            out_series.append(out_val)

        out_array = np.array(out_series)
        current_out = out_array[-1]
        prev_out = out_array[-2]

        relevant_closes = closes[calc_indices]
        abs_diff = np.abs(relevant_closes - out_array)
        current_mae = np.mean(abs_diff[-self.window :]) * self.mult

        upper = current_out + current_mae
        lower = current_out - current_mae

        # 2. Bias (EMA 50 or VWAP)
        current_close = closes[-1]
        bias_ok = False

        # Default to EMA50 if not specified
        method = getattr(self, "bias_method", "ema50")

        if method == "vwap" or method == "both":
            vwap_val = self._calculate_vwap(df)
            vwap_ok = current_close > vwap_val

        if method == "ema50" or method == "both":
            ema50 = pd.Series(closes).ewm(span=50, adjust=False).mean().iloc[-1]
            ema_ok = current_close > ema50

        if method == "vwap":
            bias_ok = vwap_ok
        elif method == "ema50":
            bias_ok = ema_ok
        elif method == "both":
            bias_ok = vwap_ok and ema_ok

        # 3. RSI
        delta = pd.Series(closes).diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_len).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_len).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        current_rsi = rsi.iloc[-1]

        # 4. Volume
        vol_sma = pd.Series(volumes).rolling(window=self.vol_len).mean().iloc[-1]
        current_vol = volumes[-1]

        # Screening Logic
        break_ok = (current_close > upper) and (current_out > prev_out)
        rsi_ok = current_rsi > self.rsi_bull
        vol_ok = current_vol > (self.vol_mult * vol_sma)

        score = int(break_ok) + int(bias_ok) + int(rsi_ok) + int(vol_ok)
        buy_signal = break_ok and bias_ok and rsi_ok and vol_ok

        return {
            "symbol": df["symbol"][0] if "symbol" in df else "N/A",
            "close": round(current_close, 2),
            "sector": sector_info,
            "break_ok": bool(break_ok),
            "bias_ok": bool(bias_ok),
            "rsi_ok": bool(rsi_ok),
            "vol_ok": bool(vol_ok),
            "score": score,
            "buy_signal": bool(buy_signal),
            "rsi_val": round(current_rsi, 2),
        }

    def scan(self, tickers, multiplier=1, timespan="day", params=None):
        # Update parameters if provided
        if params:
            self.window = int(params.get("window", self.window))
            self.sigma = float(params.get("sigma", self.sigma))
            self.mult = float(params.get("mult", self.mult))
            self.rsi_len = int(params.get("rsi_len", self.rsi_len))
            self.rsi_bull = int(params.get("rsi_bull", self.rsi_bull))
            self.rsi_bear = int(params.get("rsi_bear", self.rsi_bear))
            self.vol_len = int(params.get("vol_len", self.vol_len))
            self.vol_mult = float(params.get("vol_mult", self.vol_mult))
            self.bias_method = params.get("bias_method", "ema50")

            # Recompute weights if window or sigma changed (or just always to be safe)
            self.weights = self._compute_kernel_weights()

        # Build Sector Map efficiently
        # Reverse map SECTOR_LISTS: {Ticker: Sector}
        # sector_map = {}
        # for sec_name, sec_tickers in SECTOR_LISTS.items():
        #     for t in sec_tickers:
        #         sector_map[t] = sec_name

        results = []
        
        # Debug Info
        api_key = os.getenv("POLYGON_API_KEY")
        masked_key = f"{api_key[:4]}...{api_key[-4:]}" if api_key and len(api_key) > 8 else "None"
        print(f"\n--- STARTING SCAN ---")
        print(f"Tickers to scan: {len(tickers)}")
        print(f"Using API Key: {masked_key}")
        print(f"---------------------")

        rate_limit_hits = 0
        total_candidates = len(tickers)

        for ticker in tickers:
            df = self.fetch_candles(ticker, multiplier=multiplier, timespan=timespan)
            
            # Check if fetch failed due to Rate Limit (fetch_candles returns None and prints message)
            # We need to detect if it was a rate limit.
            # Ideally fetch_candles should return status. 
            # For now, let's assume if df is None it failed, but we added a check in fetch_candles.
            # Let's verify fetch_candles modification. 
            pass # Loop continues logic below

            if df is not None:
                df["symbol"] = ticker
                # Lookup sector
                sec = self.sector_manager.get_sector(ticker)
                # If unknown, maybe try to update on the fly?
                # For now, just report what we have.
                if sec == "Unknown":
                    # Fallback to static list just in case
                     sec = sector_map.get(ticker, "Unknown")

                res = self.calculate_indicators(df, sector_info=sec)
                if res:
                    res["symbol"] = ticker
                    results.append(res)
                    
                    # SMS Notification Trigger
                    if res["score"] == 4 and res["buy_signal"]:
                        self.notifier.send_sms(ticker, res["close"], res["score"])
                        
        # Sort results by score (descending)
        results.sort(key=lambda x: x["score"], reverse=True)
        
        metadata = {
            "total_candidates": total_candidates,
            "results_count": len(results),
            "rate_limit_hits": 0 # Placeholder if we don't return precise count from fetch_candles
        }
        return results, metadata
