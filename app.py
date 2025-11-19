from datetime import datetime
from typing import Optional

import requests
from flask import Flask, render_template, request
from pydantic import BaseModel, ValidationError

# Инициализация Flask-приложения
app = Flask(__name__, static_url_path='static')

# Настройки для Telegram бота
TELEGRAM_BOT_TOKEN = ""
TELEGRAM_CHAT_ID = -100123455666


class Lead(BaseModel):
    name: str
    phone: Optional[str] = None
    message: str


def send_to_telegram(name: str, message: str, phone: Optional[str] = None):
    """Отправляет данные заявки в Telegram чат."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Ошибка: Токен бота Telegram или ID чата не настроены.")
        return {"ok": False, "description": "Конфигурация Telegram неполная."}

    text = f"🚨 *НОВАЯ ЗАЯВКА С САЙТА CEMENT KING UZ* 🚨\n\n" \
           f"👤 *Имя:* {name}\n"
    if phone:
        text += f"📞 *Телефон:* {phone}\n"
    text += f"📝 *Сообщение:*\n{message}\n\n" \
            f"📅 *Время:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    telegram_api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }

    try:
        response = requests.post(telegram_api_url, json=payload, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Произошла ошибка при отправке запроса в Telegram: {e}")
        return {"ok": False, "description": f"Ошибка сети/запроса Telegram: {e}"}


@app.route("/", methods=["GET"])
def index():
    """Рендерит главную страницу."""
    return render_template("index.html")


@app.route("/submit_lead", methods=["POST"])
def submit_lead():
    """Принимает данные заявки и отправляет их в Telegram."""
    try:
        data = request.json
        lead = Lead(
            name=data.get('name'),
            phone=data.get('phone'),
            message=data.get('message')
        )
    except (ValidationError, TypeError):
        return {"status": "error", "message": "Неверный формат данных."}, 400

    telegram_response = send_to_telegram(lead.name, lead.message, lead.phone)

    if telegram_response.get("ok"):
        return {"status": "success", "message": "Заявка отправлена, наш менеджер скоро свяжется с вами."}
    else:
        return {"status": "error", "message": "Произошла ошибка при отправке заявки. Попробуйте еще раз."}, 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5151)
