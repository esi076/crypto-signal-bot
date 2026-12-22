def is_fundamental_triggered(coin_data: dict, fear_greed: dict) -> dict:
    """
    فیلتر فاندامنتال بهبود یافته
    از حرکت قیمت + حجم + Fear&Greed به عنوان نشانه واکنش به خبر استفاده می‌کند
    """
    score = 50.0
    reasons = []

    change_24h = coin_data.get("usd_24h_change", 0) or 0
    change_7d = coin_data.get("usd_7d_change", 0) or 0
    volume = coin_data.get("usd_24h_vol", 0) or 0

    # ========== حرکت قیمت ۲۴ ساعته ==========
    if change_24h >= 4.5:
        score += 18
        reasons.append(f"رشد قوی ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h >= 2.8:
        score += 10
        reasons.append(f"رشد متوسط ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h <= -4.5:
        score -= 18
        reasons.append(f"ریزش قوی ۲۴ساعته: {change_24h:.1f}%")
    elif change_24h <= -2.8:
        score -= 10
        reasons.append(f"ریزش متوسط ۲۴ساعته: {change_24h:.1f}%")

    # ========== حرکت هفتگی ==========
    if change_7d >= 10:
        score += 10
        reasons.append(f"رشد هفتگی قوی: {change_7d:.1f}%")
    elif change_7d <= -10:
        score -= 10
        reasons.append(f"ریزش هفتگی قوی: {change_7d:.1f}%")

    # ========== Fear & Greed ==========
    fg = fear_greed.get("value", 50)
    if fg <= 28:
        score += 14
        reasons.append(f"ترس شدید بازار (Fear & Greed: {fg})")
    elif fg <= 40:
        score += 7
        reasons.append(f"ترس بازار (Fear & Greed: {fg})")
    elif fg >= 72:
        score -= 14
        reasons.append(f"طمع شدید بازار (Fear & Greed: {fg})")
    elif fg >= 60:
        score -= 7
        reasons.append(f"طمع بازار (Fear & Greed: {fg})")

    # ========== تصمیم نهایی (نرم‌تر شده) ==========
    triggered = False
    direction = None

    if score >= 63:          # قبلاً ۷۰ بود
        triggered = True
        direction = "BUY"
    elif score <= 37:        # قبلاً ۳۰ بود
        triggered = True
        direction = "SELL"

    return {
        "triggered": triggered,
        "direction": direction,
        "score": round(score, 1),
        "reasons": reasons
    }
