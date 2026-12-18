import os
import asyncio
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, BotCommand, MenuButtonWebApp
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
APP_URL = os.getenv("APP_URL", "https://viax-ai-site.onrender.com/app/")
health = Flask(__name__)

@health.get("/")
def index():
    return "VIAX ARCADE bot is running", 200

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🚀 Открыть VIAX AI", web_app=WebAppInfo(url=APP_URL))]]
    await update.message.reply_text(
        "Добро пожаловать в VIAX AI! Здесь доступны ИИ-чат, игры, общий чат и профиль:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def open_app(update: Update, title: str, description: str):
    keyboard = [[InlineKeyboardButton("Открыть VIAX AI", web_app=WebAppInfo(url=APP_URL))]]
    await update.message.reply_text(
        f"{title}\n\n{description}\n\nВсе действия доступны внутри Mini App.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def vip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await open_app(update, "♛ VIAX VIP", "VIP стоит 2 500 игровых монет. Купи его в разделе VIP-клуба. В VIP входят значок, ежедневный бонус +50 монет и дополнительные возможности.")

async def daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await open_app(update, "🎁 Ежедневная награда", "Зайди в раздел VIP-клуба и забери ежедневные 100 монет. VIP-участники дополнительно получают +50 монет.")

async def bonus(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await open_app(update, "🪙 Бонус", "VIP-участникам доступен ежедневный бонус +50 монет. Открой приложение, чтобы забрать его.")

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await open_app(update, "👤 Профиль игрока", "В приложении отображаются игровые монеты, количество сыгранных игр, рекорды и статус VIP.")

def run_health():
    health.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))

async def post_init(application: Application):
    await application.bot.set_chat_menu_button(menu_button=MenuButtonWebApp(text="VIAX AI", web_app=WebAppInfo(url=APP_URL)))
    await application.bot.set_my_commands([
        BotCommand("start", "Открыть игровой зал"),
        BotCommand("games", "Каталог игр"),
        BotCommand("vip", "VIP-клуб и покупка"),
        BotCommand("daily", "Ежедневные монеты"),
        BotCommand("bonus", "VIP-бонус"),
        BotCommand("profile", "Профиль и рекорды"),
    ])

def main():
    if not TOKEN:
        raise RuntimeError("Set BOT_TOKEN in Render environment variables")
    threading.Thread(target=run_health, daemon=True).start()
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("games", games))
    app.add_handler(CommandHandler("vip", vip))
    app.add_handler(CommandHandler("daily", daily))
    app.add_handler(CommandHandler("bonus", bonus))
    app.add_handler(CommandHandler("profile", profile))
    # Python 3.14 no longer creates the main-thread event loop implicitly.
    asyncio.set_event_loop(asyncio.new_event_loop())
    app.run_polling()

if __name__ == "__main__":
    main()
