def is_fundamental_triggered(coin_data: dict, fear_greed: dict) -> dict:
    """
    فیلتر فاندامنتال نرم‌شده
    """
    score = 50.0
    reasons = []

    change_24h = coin_data.get("usd_24h_change", 0) or 0
    change_7d = coin_data.get("usd_7d_change", 0) or 0

    # حرکت ۲۴ ساعته
    if change_24h >= 3.0:
        score += 15
        reasons.append(f"رشد ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h >= 1.5:
        score += 8
        reasons.append(f"رشد خفیف ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h <= -3.0:
        score -= 15
        reasons.append(f"ریزش ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h <= -1.5:
        score -= 8
        reasons.append(f"ریزش خفیف ۲۴ساعته: {change_24h:.1f}%")

    # حرکت هفتگی
    if change_7d >= 7:
        score += 8
        reasons.append(f"رشد هفتگی: {change_7d:.1f}%")
    elif change_7d <= -7:
        score -= 8
        reasons.append(f"ریزش هفتگی: {change_7d:.1f}%")

    # Fear & Greed
    fg = fear_greed.get("value", 50)
    if fg <= 30:
        score += 12
        reasons.append(f"ترس بازار (FG: {fg})")
    elif fg <= 45:
        score += 5
        reasons.append(f"ترس نسبی (FG: {fg})")
    elif fg >= 70:
        score -= 12
        reasons.append(f"طمع بازار (FG: {fg})")
    elif fg >= 55:
        score -= 5
        reasons.append(f"طمع نسبی (FG: {fg})")

    # آستانه بسیار نرم‌تر
    triggered = False
    direction = None

    if score >= 54:
        triggered = True
        direction = "BUY"
    elif score <= 46:
        triggered = True
        direction = "SELL"

    return {
        "triggered": triggered,
        "direction": direction,
        "score": round(score, 1),
        "reasons": reasons
    }
