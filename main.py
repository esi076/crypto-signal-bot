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
        print(f"CoinGecko error: {e}")
        return {}

def main():
    print("Starting signal bot...")

def main():
    print("Starting signal bot...")

    # تست اجباری تلگرام
    test_ok = send_telegram_message("🔔 تست ربات - اگر این پیام را می‌بینی، تلگرام درست کار می‌کند.")
    print(f"Telegram test result: {test_ok}")
    fear_greed = fetch_fear_greed()
    print(f"Fear & Greed: {fear_greed}")

    top_coins = get_top_coins(limit=TOP_COINS_LIMIT, stablecoins=STABLECOINS)
    binance_symbols = get_binance_usdt_symbols()
    coins_to_analyze = map_coins_to_binance(top_coins, binance_symbols)

    # برای سرعت و پایداری، فقط ۸۰ تای اول را عمیق بررسی می‌کنیم
    coins_to_analyze = coins_to_analyze[:25]
    print(f"Analyzing {len(coins_to_analyze)} coins...")

    if not coins_to_analyze:
        print("No coins to analyze.")
        return

    gecko_ids = [c["id"] for c in coins_to_analyze]
    gecko_data = fetch_coingecko_simple(gecko_ids)

    full_signals = []
    all_scored = []

    for coin in coins_to_analyze:
        symbol = coin["symbol"]
        coin_id = coin["id"]
        print(f"Checking {symbol}...")

        coin_data = gecko_data.get(coin_id, {})
        fund_result = is_fundamental_triggered(coin_data, fear_greed)

        dfs = {}
        for tf_name, tf in TIMEFRAMES.items():
            df = fetch_ohlcv(symbol, tf, CANDLE_LIMIT)
            if not df.empty:
                dfs[tf_name] = df

        if len(dfs) < 2:
            continue

        score_data = calculate_final_score(dfs)
        final_score = score_data["final_score"]

        # جهت را از فاندامنتال یا از خود امتیاز تکنیکال می‌گیریم
        if fund_result["triggered"]:
            direction = fund_result["direction"]
        else:
            direction = "BUY" if final_score >= 55 else "SELL" if final_score <= 45 else None

        item = {
            "symbol": symbol,
            "direction": direction,
            "final_score": final_score,
            "fund_score": fund_result["score"],
            "tech": score_data["technical"],
            "vol": score_data["volume"],
            "fund_result": fund_result,
            "dfs": dfs,
            "score_data": score_data
        }
        all_scored.append(item)

        # سیگنال کامل
        if direction == "BUY" and final_score >= BUY_THRESHOLD:
            full_signals.append(item)
        elif direction == "SELL" and final_score <= SELL_THRESHOLD:
            full_signals.append(item)

    # ارسال سیگنال‌های کامل
    signals_sent = 0
    for item in full_signals:
        main_df = item["dfs"].get("4h") or item["dfs"].get("1h") or list(item["dfs"].values())[0]
        levels = calculate_entry_exit(main_df, item["direction"])
        message = format_signal(
            item["symbol"], item["direction"], item["score_data"], levels, item["fund_result"]
        )
        if send_telegram_message(message):
            signals_sent += 1
            print(f"Full signal sent: {item['symbol']}")

    # ========== گزارش ۵ ارز برتر ==========
    # مرتب‌سازی: بالاترین و پایین‌ترین امتیازها
    all_scored_sorted = sorted(all_scored, key=lambda x: x["final_score"], reverse=True)

    top_buy = [x for x in all_scored_sorted if x["final_score"] >= 55][:3]
    top_sell = [x for x in sorted(all_scored, key=lambda x: x["final_score"]) if x["final_score"] <= 45][:2]

    report_items = top_buy + top_sell

    if report_items:
        lines = ["📋 <b>گزارش برترین فرصت‌ها</b>\n"]
        for i, item in enumerate(report_items, 1):
            emoji = "🟢" if item["final_score"] >= 55 else "🔴" if item["final_score"] <= 45 else "⚪"
            direction = item["direction"] or ("BUY" if item["final_score"] >= 55 else "SELL")
            lines.append(
                f"{i}. {emoji} <b>{item['symbol']}</b> | {direction}\n"
                f"   Score: {item['final_score']} | Tech: {item['tech']} | Fund: {item['fund_score']}"
            )
        send_telegram_message("\n".join(lines))
        print("Report sent.")
    else:
        # حتی اگر چیزی نبود، یک پیام وضعیت بفرست
        send_telegram_message(
            f"📊 اسکن انجام شد\n"
            f"تعداد ارز بررسی‌شده: {len(all_scored)}\n"
            f"Fear & Greed: {fear_greed.get('value')} ({fear_greed.get('classification')})\n"
            f"سیگنال کاملی پیدا نشد."
        )
        print("Status message sent.")

    print(f"Done. Full signals: {signals_sent}")

if __name__ == "__main__":
    main()
