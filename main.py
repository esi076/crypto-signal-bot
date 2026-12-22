import os
from dotenv import load_dotenv
from config import (
    TOP_COINS_LIMIT, TIMEFRAMES, BUY_THRESHOLD, SELL_THRESHOLD,
    CANDLE_LIMIT, STABLECOINS
)
from utils.data_fetcher import (
    fetch_ohlcv, fetch_fear_greed, get_top_coins,
    get_binance_usdt_symbols, map_coins_to_binance
)
from analysis.fundamental import is_fundamental_triggered
from analysis.scorer import calculate_final_score, calculate_entry_exit
from utils.telegram import send_telegram_message, format_signal
import requests

load_dotenv()

def fetch_coingecko_simple(ids: list) -> dict:
    """دریافت داده ساده قیمت و تغییرات از CoinGecko"""
    try:
        # به خاطر محدودیت رایگان، حداکثر ۵۰ تا در هر درخواست
        result = {}
        for i in range(0, len(ids), 50):
            batch = ids[i:i+50]
            ids_str = ",".join(batch)
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {
                "ids": ids_str,
                "vs_currencies": "usd",
                "include_24hr_change": "true",
                "include_7d_change": "true",
                "include_24hr_vol": "true"
            }
            res = requests.get(url, params=params, timeout=20)
            if res.status_code == 200:
                result.update(res.json())
        return result
    except Exception as e:
        print(f"CoinGecko simple price error: {e}")
        return {}

def main():
    print("Starting signal bot (
