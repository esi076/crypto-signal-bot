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

                if len(dfs) < 2:
                    continue

                score_data = calculate_final_score(dfs)
                final_score = score_data["final_score"]

                if fund_result["triggered"]:
                    direction = fund_result["direction"]
                else:
                    if final_score >= 58:
                        direction = "BUY"
                    elif final_score <= 42:
                        direction = "SELL"
                    else:
                        direction = None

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

                if direction == "BUY" and final_score >= BUY_THRESHOLD:
                    full_signals.append(item)
                elif direction == "SELL" and final_score <= SELL_THRESHOLD:
                    full_signals.append(item)

            except Exception as e:
                print(f"Error on {coin.get('symbol')}: {e}")
                continue

        for item in full_signals:
            try:
                main_df = item["dfs"].get("4h") or item["dfs"].get("1h") or list(item["dfs"].values())[0]
                levels = calculate_entry_exit(main_df, item["direction"])
                message = format_signal(
                    item["symbol"], item["direction"],
                    item["score_data"], levels, item["fund_result"]
                )
                send_telegram_message(message)
            except Exception as e:
                print(f"Signal send error: {e}")

        if all_scored:
            sorted_scores = sorted(all_scored, key=lambda x: x["final_score"], reverse=True)
            top_items = sorted_scores[:5]

            fg_value = fear_greed.get('value', 50)
fg_text = fear_greed.get('classification', '')

lines = [
    "📋 <b>گزارش اسکن بازار</b>",
    f"🧠 Fear & Greed: <b>{fg_value}</b> ({fg_text})",
    "────────────────",
]

for i, item in enumerate(top_items, 1):
    score = item["final_score"]
    if score >= 55:
        emoji = "🟢"
        status = "خرید نسبی"
    elif score <= 45:
        emoji = "🔴"
        status = "فروش نسبی"
    else:
        emoji = "⚪"
        status = "خنثی"

    lines.append(
        f"{i}. {emoji} <b>{item['symbol']}</b> | {status}\n"
        f"┣ Score: <b>{score}</b>\n"
        f"┣ Tech: {item['tech']} | Vol: {item['vol']}\n"
        f"┗ Fund: {item['fund_score']}"
    )

lines.append("────────────────")
lines.append("⏱ اسکن بعدی طبق برنامه انجام می‌شود")

send_telegram_message("\n".join(lines))
        else:
            send_telegram_message(
                f"اسکن تمام شد.\n"
                f"تعداد ارز بررسی‌شده: {len(coins_to_analyze)}\n"
                f"Fear & Greed: {fear_greed.get('value')}\n"
                f"امتیاز قابل‌توجهی پیدا نشد."
            )

        send_telegram_message("✅ اسکن کامل شد.")

    except Exception as e:
        err = traceback.format_exc()
        print(err)
        send_telegram_message(f"❌ خطا در اجرا:\n{str(e)[:500]}")

if __name__ == "__main__":
    main()
