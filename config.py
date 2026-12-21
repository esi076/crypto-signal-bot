# ====================== تنظیمات اصلی ======================

SYMBOLS = [
    "BTC/USDT",
    "ETH/USDT",
    "BNB/USDT",
    "SOL/USDT",
    "XRP/USDT",
    "ADA/USDT",
    "DOGE/USDT",
    "AVAX/USDT",
    "DOT/USDT",
    "LINK/USDT",
]

TIMEFRAMES = {
    "1h": "1h",
    "4h": "4h",
    "1d": "1d",
}

TIMEFRAME_WEIGHTS = {
    "1h": 0.25,
    "4h": 0.35,
    "1d": 0.40,
}

BUY_THRESHOLD = 73
SELL_THRESHOLD = 27

CANDLE_LIMIT = 150

SIGNAL_COOLDOWN_HOURS = 4
