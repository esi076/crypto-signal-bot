# ====================== تنظیمات اصلی ======================

# به جای لیست ثابت، از ۲۰۰ ارز برتر استفاده می‌کنیم
TOP_COINS_LIMIT = 200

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

# حداقل امتیاز تکنیکال + حجم بعد از تأیید فاندامنتال
BUY_THRESHOLD = 52
SELL_THRESHOLD = 48

CANDLE_LIMIT = 150

# تنظیمات حد ضرر و حد سود
ATR_MULTIPLIER_SL = 1.5      # حد ضرر = 1.5 برابر ATR
RISK_REWARD_RATIO = 2.0      # حد سود = 2 برابر حد ضرر

# لیست استیبل‌کوین‌هایی که باید حذف شوند
STABLECOINS = {
    STABLECOINS = {
  "usdc", "busd", "dai", "tusd", "fdusd", "usdp", "usdd",
    "gusd", "frax", "lusd", "ustc", "eurs", "eurt", "pyusd", "usde", "usds"
}
