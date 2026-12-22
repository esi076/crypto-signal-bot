def is_fundamental_triggered(coin_data: dict, fear_greed: dict) -> dict:
    """
    فیلتر فاندامنتال - اگر شرایط برقرار باشد، True برمی‌گرداند
    همراه با دلیل و امتیاز
    """
    score = 50.0
    reasons = []

    change_24h = coin_data.get("usd_24h_change", 0) or 0
    change_7d = coin_data.get("usd_7d_change", 0) or 0
    volume = coin_data.get("usd_24h_vol", 0) or 0

    # واکنش قوی قیمت (نشانه خبر)
    if change_24h >= 6:
        score += 20
        reasons.append(f"رشد قوی ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h <= -6:
        score -= 20
        reasons.append(f"ریزش قوی ۲۴ساعته: {change_24h:.1f}%")

    if change_7d >= 12:
        score += 12
        reasons.append(f"رشد هفتگی: {change_7d:.1f}%")
    elif change_7d <= -12:
        score -= 12
        reasons.append(f"ریزش هفتگی: {change_7d:.1f}%")

    # Fear & Greed
    fg = fear_greed.get("value", 50)
    if fg <= 25:
        score += 15
        reasons.append(f"Fear & Greed بسیار پایین ({fg})")
    elif fg >= 75:
        score -= 15
        reasons.append(f"Fear & Greed بسیار بالا ({fg})")

    # تصمیم‌گیری
    triggered = False
    direction = None

    if score >= 70:
        triggered = True
        direction = "BUY"
    elif score <= 30:
        triggered = True
        direction = "SELL"

    return {
        "triggered": triggered,
        "direction": direction,
        "score": round(score, 1),
        "reasons": reasons
    }
