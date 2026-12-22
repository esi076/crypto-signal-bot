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
    try:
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
    print("Starting signal bot (Fundamental First + Report)...")

    fear_greed = fetch_fear_greed()
    print(f"Fear & Greed: {fear_greed}")

    top_coins = get_top_coins(limit=TOP_COINS_LIMIT, stablecoins=STABLECOINS)
    print(f"Top coins fetched: {len(top_coins)}")

    binance_symbols = get_binance_usdt_symbols()
    print(f"Binance USDT pairs: {len(binance_symbols)}")

    coins_to_analyze = map_coins_to_binance(top_coins, binance_symbols)
    print(f"Coins available on Binance: {len(coins_to_analyze)}")

    if not coins_to_analyze:
        print("No coins to analyze.")
        return

    gecko_ids = [c["id"] for c in coins_to_analyze]
    gecko_data = fetch_coingecko_simple(gecko_ids)

    signals_sent = 0
    near_signals = []  # برای گزارش ارزهای نزدیک به سیگنال

    for coin in coins_to_analyze:
        symbol = coin["symbol"]
        coin_id = coin["id"]
        print(f"\nChecking {symbol}...")

        coin_data = gecko_data.get(coin_id, {})
        fund_result = is_fundamental_triggered(coin_data, fear_greed)

        if not fund_result["triggered"]:
            print(f"  -> Fundamental not triggered (score: {fund_result['score']})")
            continue

        print(f"  -> Fundamental triggered: {fund_result['direction']} (score: {fund_result['score']})")

        dfs = {}
        for tf_name, tf in TIMEFRAMES.items():
            df = fetch_ohlcv(symbol, tf, CANDLE_LIMIT)
            if not df.empty:
                dfs[tf_name] = df

        if len(dfs) < 2:
            print(f"  -> Not enough candle data")
            continue

        score_data = calculate_final_score(dfs)
        final_score = score_data["final_score"]
        direction = fund_result["direction"]

        # سیگنال کامل
        confirmed = False
        if direction == "BUY" and final_score >= BUY_THRESHOLD:
            confirmed = True
        elif direction == "SELL" and final_score <= SELL_THRESHOLD:
            confirmed = True

        if confirmed:
            main_df = dfs.get("4h") or dfs.get("1h") or list(dfs.values())[0]
            levels = calculate_entry_exit(main_df, direction)

            message = format_signal(symbol, direction, score_data, levels, fund_result)
            success = send_telegram_message(message)

            if success:
                print(f"  Signal sent: {direction} | Score: {final_score}")
                signals_sent += 1
            else:
                print(f"  Failed to send signal")
        else:
            # ذخیره برای گزارش نزدیک‌ها
            near_signals.append({
                "symbol": symbol,
                "direction": direction,
                "final_score": final_score,
                "fund_score": fund_result["score"],
                "tech": score_data["technical"],
                "vol": score_data["volume"],
                "reasons": fund_result.get("reasons", [])
            })
            print(f"  -> Near signal (score: {final_score})")

    # ========== ارسال گزارش ارزهای نزدیک ==========
    if near_signals:
        # مرتب‌سازی بر اساس نزدیکی به آستانه
        def sort_key(item):
            if item["direction"] == "BUY":
                return -item["final_score"]
            else:
                return item["final_score"]

        near_signals = sorted(near_signals, key=sort_key)[:5]

        report_lines = ["📋 <b>گزارش ارزهای نزدیک به سیگنال</b>\n"]
        for i, item in enumerate(near_signals, 1):
            emoji = "🟢" if item["direction"] == "BUY" else "🔴"
            report_lines.append(
                f"{i}. {emoji} <b>{item['symbol']}</b> | {item['direction']}\n"
                f"   Score: {item['final_score']} | Fund: {item['fund_score']} | Tech: {item['tech']}"
            )

        report_text = "\n".join(report_lines)
        send_telegram_message(report_text)
        print(f"\nNear-signal report sent ({len(near_signals)} coins)")

    print(f"\nDone. Full signals sent: {signals_sent}")

if __name__ == "__main__":
    main()
