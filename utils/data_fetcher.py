import ccxt
import pandas as pd
import requests
import time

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

def get_top_coins(limit: int = 200, stablecoins: set = None) -> list:
    """
    دریافت ۲۰۰ ارز برتر از CoinGecko و حذف استیبل‌کوین‌ها
    خروجی: لیستی از دیکشنری شامل id, symbol, name
    """
    if stablecoins is None:
        stablecoins = set()

    try:
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": limit,
            "page": 1,
            "sparkline": "false"
        }
        res = requests.get(url, params=params, timeout=20)
        res.raise_for_status()
        data = res.json()

        coins = []
        for coin in data:
            symbol = coin["symbol"].lower()
            if symbol not in stablecoins:
                coins.append({
                    "id": coin["id"],
                    "symbol": coin["symbol"].upper(),
                    "name": coin["name"],
                    "market_cap_rank": coin.get("market_cap_rank")
                })
        return coins
    except Exception as e:
        print(f"Error fetching top coins: {e}")
        return []

def get_binance_usdt_symbols() -> set:
    """دریافت تمام جفت‌ارزهای USDT موجود در بایننس"""
    try:
        markets = exchange.load_markets()
        symbols = set()
        for symbol, market in markets.items():
            if market.get("quote") == "USDT" and market.get("spot") and market.get("active"):
                symbols.add(symbol)
        return symbols
    except Exception as e:
        print(f"Error loading Binance markets: {e}")
        return set()

def map_coins_to_binance(coins: list, binance_symbols: set) -> list:
    """
    فقط کوین‌هایی را نگه می‌دارد که جفت USDT در بایننس دارند
    """
    mapped = []
    for coin in coins:
        symbol = f"{coin['symbol']}/USDT"
        if symbol in binance_symbols:
            mapped.append({
                "symbol": symbol,
                "id": coin["id"],
                "name": coin["name"]
            })
    return mapped
