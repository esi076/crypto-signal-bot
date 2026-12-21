import pandas as pd
import pandas_ta as ta

def calculate_technical_score(df: pd.DataFrame) -> float:
    if df.empty or len(df) < 50:
        return 50.0

    df = df.copy()

    df["rsi"] = ta.rsi(df["close"], length=14)
    macd = ta.macd(df["close"])
    df = pd.concat([df, macd], axis=1)
    df["ema20"] = ta.ema(df["close"], length=20)
    df["ema50"] = ta.ema(df["close"], length=50)
    df["ema200"] = ta.ema(df["close"], length=200)
    bb = ta.bbands(df["close"], length=20)
    df = pd.concat([df, bb], axis=1)

    latest = df.iloc[-1]
    prev = df.iloc[-2]

    score = 50.0

    # RSI
    rsi = latest["rsi"]
    if rsi < 30:
        score += 18
    elif rsi < 40:
        score += 10
    elif rsi > 70:
        score -= 18
    elif rsi > 60:
        score -= 10

    # MACD
    if latest["MACD_12_26_9"] > latest["MACDs_12_26_9"] and prev["MACD_12_26_9"] <= prev["MACDs_12_26_9"]:
        score += 12
    elif latest["MACD_12_26_9"] < latest["MACDs_12_26_9"] and prev["MACD_12_26_9"] >= prev["MACDs_12_26_9"]:
        score -= 12
    elif latest["MACD_12_26_9"] > latest["MACDs_12_26_9"]:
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
    if latest["close"] < latest["BBL_20_2.0"]:
        score += 8
    elif latest["close"] > latest["BBU_20_2.0"]:
        score -= 8

    return max(0, min(100, score))
