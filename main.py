import os
from dotenv import load_dotenv
from config import SYMBOLS, TIMEFRAMES, BUY_THRESHOLD, SELL_THRESHOLD, CANDLE_LIMIT
from utils.data_fetcher import fetch_ohlcv, fetch_fear_greed, fetch_coingecko_simple
from analysis.scorer import calculate_final_score
from utils.telegram import send_telegram_message, format_signal

load_dotenv()

COINGECKO_IDS = {
    "BTC/USDT": "bitcoin",
    "ETH/USDT": "ethereum",
    "BNB/USDT": "binancecoin",
    "SOL/USDT": "solana",
    "XRP/USDT": "ripple",
    "ADA/USDT": "cardano",
    "DOGE/USDT": "dogecoin",
    "AVAX/USDT": "avalanche-2",
    "DOT/USDT": "polkadot",
    "LINK/USDT": "chainlink",
}

def main():
    print("Starting signal bot...")

    fear_greed = fetch_fear_greed()
    print(f"Fear & Greed: {fear_greed}")

    gecko_ids = list(COINGECKO_IDS.values())
    gecko_data = fetch_coingecko_simple(gecko_ids)

    signals_sent = 0

    for symbol in SYMBOLS:
        print(f"\nAnalyzing {symbol}...")

        dfs = {}
        for tf_name, tf in TIMEFRAMES.items():
            df = fetch_ohlcv(symbol, tf, CANDLE_LIMIT)
            if not df.empty:
                dfs[tf_name] = df

        if len(dfs) < 2:
            print(f"Not enough data for {symbol}")
            continue

        coin_id = COINGECKO_IDS.get(symbol)
        coin_data = gecko_data.get(coin_id, {}) if coin_id else {}

        score_data = calculate_final_score(dfs, coin_data, fear_greed)
        final_score = score_data["final_score"]

        price = dfs["1h"]["close"].iloc[-1] if "1h" in dfs else 0

        direction = None
        if final_score >= BUY_THRESHOLD:
            direction = "BUY"
        elif final_score <= SELL_THRESHOLD:
            direction = "SELL"

        if direction:
            message = format_signal(symbol, direction, score_data, price)
            success = send_telegram_message(message)
            if success:
                print(f"Signal sent for {symbol} ({direction}) - Score: {final_score}")
                signals_sent += 1
            else:
                print(f"Failed to send signal for {symbol}")
        else:
            print(f"No signal for {symbol} (Score: {final_score})")

    print(f"\nDone. Total signals sent: {signals_sent}")

if __name__ == "__main__":
    main()
