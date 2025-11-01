import os
import requests
import threading
import time
from datetime import datetime
from flask import Flask

app = Flask('')

# ✅ Telegram token & chat ID from environment variables
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    raise Exception("Please set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID as environment variables.")

@app.route('/')
def home():
    return "Bot is Running!", 200

def get_log_filename():
    return f"ping_log_{datetime.now().strftime('%Y-%m-%d')}.txt"

def log_message(message):
    with open(get_log_filename(), "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} - {message}\n")

def cleanup_old_logs():
    current_file = get_log_filename()
    for file in os.listdir():
        if file.startswith("ping_log_") and file != current_file:
            os.remove(file)

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"Telegram send failed: {e}")

def ping_self():
    while True:
        try:
            url = "https://your-render-app-url.onrender.com/"
            r = requests.get(url)
            log_message(f"Self-ping status: {r.status_code}")
        except Exception as e:
            log_message(f"Ping failed: {e}")
        cleanup_old_logs()
        time.sleep(240)

def run_server():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    threading.Thread(target=run_server, daemon=True).start()
    threading.Thread(target=ping_self, daemon=True).start()

if __name__ == "__main__":
    keep_alive()
    send_telegram_message("✅ Bot Started Successfully!")
    while True:
        time.sleep(60)
