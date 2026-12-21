def calculate_fundamental_score(coin_data: dict, fear_greed: dict) -> float:
    score = 50.0

    change_24h = coin_data.get("usd_24h_change", 0) or 0
    change_7d = coin_data.get("usd_7d_change", 0) or 0

    if change_24h > 8:
        score += 12
    elif change_24h > 4:
        score += 7
    elif change_24h < -8:
        score -= 12
    elif change_24h < -4:
        score -= 7

    if change_7d > 15:
        score += 10
    elif change_7d < -15:
        score -= 10

    fg = fear_greed.get("value", 50)
    if fg < 25:
        score += 15
    elif fg < 40:
        score += 8
    elif fg > 75:
        score -= 15
    elif fg > 60:
        score -= 8

    return max(0, min(100, score))
