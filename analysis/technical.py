import pandas as pd
import ta

def calculate_technical_score(df: pd.DataFrame) -> float:
    if df.empty or len(df) < 50:
        return 50.0

    df = df.copy()

    # اندیکاتورها با کتابخانه ta
    df["rsi"] = ta.momentum.RSIIndicator(df["close"], window=14).rsi()
    
    macd_indicator = ta.trend.MACD(df["close"])
    df["macd"] = macd_indicator.macd()
    df["macd_signal"] = macd_indicator.macd_signal()
    
    df["ema20"] = ta.trend.EMAIndicator(df["close"], window=20).ema_indicator()
    df["ema50"] = ta.trend.EMAIndicator(df["close"], window=50).ema_indicator()
    df["ema200"] = ta.trend.EMAIndicator(df["close"], window=200).ema_indicator()
    
    bollinger = ta.volatility.BollingerBands(df["close"], window=20)
    df["bb_high"] = bollinger.bollinger_hband()
    df["bb_low"] = bollinger.bollinger_lband()

    latest = df.iloc[-1]
    prev = df.iloc[-2]

    score = 50.0

    # RSI
    rsi = latest["rsi"]
    if pd.isna(rsi):
        return 50.0
        
    if rsi < 30:
        score += 18
    elif rsi < 40:
        score += 10
    elif rsi > 70:
        score -= 18
    elif rsi > 60:
        score -= 10

    # MACD
    if latest["macd"] > latest["macd_signal"] and prev["macd"] <= prev["macd_signal"]:
        score += 12
    elif latest["macd"] < latest["macd_signal"] and prev["macd"] >= prev["macd_signal"]:
        score -= 12
    elif latest["macd"] > latest["macd_signal"]:
        score += 5
    else:
        score -= 5

    # EMA Trend
    if latest["close"] > latest["ema20"] > latest["ema50"]:
        score += 10
    elif latest["close"] < latest["ema20"] < latest["ema50"]:
        score -= 10

    if latest["close"] > latest["ema200"]:
        score += 8
    else:
        score -= 8

    # Bollinger Bands
    if latest["close"] < latest["bb_low"]:
        score += 8
    elif latest["close"] > latest["bb_high"]:
        score -= 8

    return max(0, min(100, score))
