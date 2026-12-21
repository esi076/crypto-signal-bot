import pandas as pd

def calculate_volume_score(df: pd.DataFrame) -> float:
    if df.empty or len(df) < 30:
        return 50.0

    df = df.copy()
    df["vol_ma"] = df["volume"].rolling(20).mean()
    latest = df.iloc[-1]

    rel_vol = latest["volume"] / latest["vol_ma"] if latest["vol_ma"] > 0 else 1

    score = 50.0

    if rel_vol > 2.5:
        score += 25
    elif rel_vol > 1.8:
        score += 15
    elif rel_vol > 1.3:
        score += 8
    elif rel_vol < 0.6:
        score -= 12
    elif rel_vol < 0.8:
        score -= 6

    recent_vol = df["volume"].tail(5).mean()
    older_vol = df["volume"].iloc[-15:-5].mean()
    
    if recent_vol > older_vol * 1.4:
        score += 10
    elif recent_vol < older_vol * 0.7:
        score -= 8

    return max(0, min(100, score))
