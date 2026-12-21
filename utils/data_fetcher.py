import ccxt
import pandas as pd
import requests

exchange = ccxt.binance({
    "enableRateLimit": True,
    "options": {"defaultType": "spot"}
})

def fetch_ohlcv(symbol: str, timeframe: str, limit: int = 150) -> pd.DataFrame:
    try:
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
        return df
    except Exception as e:
        print(f"Error fetching {symbol} {timeframe}: {e}")
        return pd.DataFrame()

def fetch_fear_greed() -> dict:
    try:
        url = "https://api.alternative.me/fng/?limit=1"
        res = requests.get(url, timeout=10).json()
        data = res["data"][0]
        return {
            "value": int(data["value"]),
            "classification": data["value_classification"]
        }
    except Exception:
        return {"value": 50, "classification": "Neutral"}

def fetch_coingecko_simple(ids: list) -> dict:
    try:
        ids_str = ",".join(ids)
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": ids_str,
            "vs_currencies": "usd",
            "include_24hr_change": "true",
            "include_7d_change": "true",
            "include_24hr_vol": "true",
            "include_market_cap": "true"
        }
        res = requests.get(url, params=params, timeout=15).json()
        return res
    except Exception as e:
        print(f"CoinGecko error: {e}")
        return {}
