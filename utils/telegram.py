import requests
import os
from datetime import datetime, timezone

def send_telegram_message(text: str) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("Telegram credentials missing")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }

    try:
        res = requests.post(url, json=payload, timeout=15)
        return res.status_code == 200
    except Exception as e:
        print(f"Telegram error: {e}")
        return False

def format_signal(symbol: str, direction: str, score_data: dict, levels: dict, fund_info: dict) -> str:
    emoji = "🟢" if direction == "BUY" else "🔴"
    score = score_data["final_score"]

    reasons_text = ""
    if fund_info.get("reasons"):
        reasons_text = "\n".join([f"• {r}" for r in fund_info["reasons"]])

    text = f"""
{emoji} <b>{direction} SIGNAL</b> {emoji}

<b>Symbol:</b> {symbol}
<b>Score:</b> {score}/100

📊 Technical: {score_data['technical']}
📈 Volume: {score_data['volume']}
🧠 Fundamental: {fund_info.get('score', '-')}

<b>نقطه ورود:</b> {levels['entry']}
<b>حد ضرر:</b> {levels['stop_loss']}
<b>حد سود:</b> {levels['take_profit']}

<b>دلیل فاندامنتال:</b>
{reasons_text if reasons_text else "—"}

⏱ {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}
""".strip()
    return text
