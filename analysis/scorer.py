from analysis.technical import calculate_technical_score
from analysis.volume import calculate_volume_score
from analysis.fundamental import calculate_fundamental_score
from config import TIMEFRAME_WEIGHTS

def calculate_final_score(dfs: dict, coin_data: dict, fear_greed: dict) -> dict:
    tech_scores = {}
    vol_scores = {}

    for tf, df in dfs.items():
        tech_scores[tf] = calculate_technical_score(df)
        vol_scores[tf] = calculate_volume_score(df)

    weighted_tech = sum(tech_scores[tf] * TIMEFRAME_WEIGHTS[tf] for tf in tech_scores)
    weighted_vol = sum(vol_scores[tf] * TIMEFRAME_WEIGHTS[tf] for tf in vol_scores)

    fund_score = calculate_fundamental_score(coin_data, fear_greed)

    final = (weighted_tech * 0.50) + (weighted_vol * 0.25) + (fund_score * 0.25)

    return {
        "final_score": round(final, 1),
        "technical": round(weighted_tech, 1),
        "volume": round(weighted_vol, 1),
        "fundamental": round(fund_score, 1),
        "details": {
            "tech_by_tf": {k: round(v, 1) for k, v in tech_scores.items()},
            "vol_by_tf": {k: round(v, 1) for k, v in vol_scores.items()},
        }
    }
