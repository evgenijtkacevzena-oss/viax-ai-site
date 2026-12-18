import os
import asyncio
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
APP_URL = os.getenv("APP_URL", "https://viax-arcade.onrender.com")
health = Flask(__name__)

@health.get("/")
def index():
    return "VIAX ARCADE bot is running", 200

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🎮 Играть", web_app=WebAppInfo(url=APP_URL))]]
    await update.message.reply_text(
        "Добро пожаловать в VIAX ARCADE! Выбирай игру:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

def run_health():
    health.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))

def main():
    if not TOKEN:
        raise RuntimeError("Set BOT_TOKEN in Render environment variables")
    threading.Thread(target=run_health, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("games", games))
    # Python 3.14 no longer creates the main-thread event loop implicitly.
    asyncio.set_event_loop(asyncio.new_event_loop())
    app.run_polling()

if __name__ == "__main__":
    main()
