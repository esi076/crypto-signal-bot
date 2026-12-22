import pandas as pd
import ta
from analysis.technical import calculate_technical_score
from analysis.volume import calculate_volume_score
from config import TIMEFRAME_WEIGHTS, ATR_MULTIPLIER_SL, RISK_REWARD_RATIO

def calculate_atr(df: pd.DataFrame, period: int = 14) -> float:
    """محاسبه ATR برای تعیین حد ضرر"""
    if df.empty or len(df) < period + 5:
        return 0.0
    try:
        atr = ta.volatility.AverageTrueRange(
            high=df["high"],
            low=df["low"],
            close=df["close"],
            window=period
        ).average_true_range()
        return float(atr.iloc[-1])
    except Exception:
        return 0.0

def calculate_entry_exit(df: pd.DataFrame, direction: str) -> dict:
    """
    محاسبه نقطه ورود، حد ضرر و حد سود
    """
    if df.empty:
        return {"entry": 0, "stop_loss": 0, "take_profit": 0}

    entry = float(df["close"].iloc[-1])
    atr = calculate_atr(df)

    if atr == 0:
        # اگر ATR محاسبه نشد، از درصد ثابت استفاده می‌کنیم
        atr = entry * 0.015

    sl_distance = atr * ATR_MULTIPLIER_SL
    tp_distance = sl_distance * RISK_REWARD_RATIO

    if direction == "BUY":
        stop_loss = entry - sl_distance
        take_profit = entry + tp_distance
    else:  # SELL
        stop_loss = entry + sl_distance
        take_profit = entry - tp_distance

    return {
        "entry": round(entry, 6),
        "stop_loss": round(stop_loss, 6),
        "take_profit": round(take_profit, 6),
        "atr": round(atr, 6)
    }

def calculate_final_score(dfs: dict) -> dict:
    """
    محاسبه امتیاز تکنیکال + حجم (بعد از تأیید فاندامنتال)
    """
    tech_scores = {}
    vol_scores = {}

    for tf, df in dfs.items():
        tech_scores[tf] = calculate_technical_score(df)
        vol_scores[tf] = calculate_volume_score(df)

    weighted_tech = sum(tech_scores[tf] * TIMEFRAME_WEIGHTS.get(tf, 0) for tf in tech_scores)
    weighted_vol = sum(vol_scores[tf] * TIMEFRAME_WEIGHTS.get(tf, 0) for tf in vol_scores)

    # وزن نهایی: تکنیکال ۷۰٪ | حجم ۳۰٪
    final = (weighted_tech * 0.70) + (weighted_vol * 0.30)

    return {
        "final_score": round(final, 1),
        "technical": round(weighted_tech, 1),
        "volume": round(weighted_vol, 1),
        "details": {
            "tech_by_tf": {k: round(v, 1) for k, v in tech_scores.items()},
            "vol_by_tf": {k: round(v, 1) for k, v in vol_scores.items()},
        }
    }
