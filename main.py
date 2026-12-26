import os
import traceback
from dotenv import load_dotenv
from config import (
    TOP_COINS_LIMIT, TIMEFRAMES, BUY_THRESHOLD, SELL_THRESHOLD,
    CANDLE_LIMIT, STABLECOINS
)
from utils.data_fetcher import (
    fetch_ohlcv, fetch_fear_greed, get_top_coins, map_coins_to_binance
)
from analysis.fundamental import is_fundamental_triggered
from analysis.scorer import calculate_final_score, calculate_entry_exit
from utils.telegram import send_telegram_message, format_signal
import requests

load_dotenv()

def fetch_coingecko_simple(ids: list) -> dict:
    try:
        result = {}
        for i in range(0, len(ids), 40):
            batch = ids[i:i+40]
            ids_str = ",".join(batch)
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {
                "ids": ids_str,
                "vs_currencies": "usd",
                "include_24hr_change": "true",
                "include_7d_change": "true",
                "include_24hr_vol": "true"
            }
            res = requests.get(url, params=params, timeout=15)
            if res.status_code == 200:
                result.update(res.json())
        return result
    except Exception as e:
        print(f"CoinGecko error: {e}")
        return {}

def main():
    try:
        send_telegram_message("🔔 شروع اسکن...")

        fear_greed = fetch_fear_greed()
        print(f"Fear & Greed: {fear_greed}")

        top_coins = get_top_coins(limit=100, stablecoins=STABLECOINS)
        send_telegram_message(f"تعداد top_coins: {len(top_coins)}")

        coins_to_analyze = map_coins_to_binance(top_coins)
        send_telegram_message(f"تعداد بعد از نگاشت: {len(coins_to_analyze)}")

        coins_to_analyze = coins_to_analyze[:20]
        print(f"Analyzing {len(coins_to_analyze)} coins")

        if not coins_to_analyze:
            send_telegram_message("هیچ ارزی برای تحلیل پیدا نشد.")
            return

        gecko_ids = [c["id"] for c in coins_to_analyze]
        gecko_data = fetch_coingecko_simple(gecko_ids)

        full_signals = []
        all_scored = []

        for coin in coins_to_analyze:
            try:
                symbol = coin["symbol"]
                coin_id = coin["id"]
                print(f"Checking {symbol}...")

                coin_data = gecko_data.get(coin_id, {})
                fund_result = is_fundamental_triggered(coin_data, fear_greed)

                dfs = {}
                for tf_name, tf in TIMEFRAMES.items():
                    df = fetch_ohlcv(symbol, tf, CANDLE_LIMIT)
                    if not df.empty and len(df) > 50:
                        dfs[tf_name] = df
