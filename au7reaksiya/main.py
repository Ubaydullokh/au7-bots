"""Kanal kuzatuvchi bot - asosiy fayl."""
import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    MessageReactionHandler,
    filters,
)
import db
import handlers

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def main():
    db.init()
    app = Application.builder().token(__import__("config").BOT_TOKEN).build()

    # /start
    app.add_handler(CommandHandler("start", handlers.start))

    # Admin buyruqlari
    app.add_handler(CommandHandler("reactions", handlers.reactions_cmd))
    app.add_handler(CommandHandler("top", handlers.top_cmd))
    app.add_handler(CommandHandler("topusers", handlers.top_users_cmd))
    app.add_handler(CommandHandler("stats", handlers.stats_cmd))
    app.add_handler(CommandHandler("react", handlers.react_cmd))

    # Kanalga yangi post chiqsa - avto reaksiya
    app.add_handler(
        MessageHandler(filters.ChatType.CHANNEL, handlers.on_channel_post)
    )

    # Kanalda reaksiya bo'lganda
    app.add_handler(MessageReactionHandler(handlers.on_reaction))

    print("📡 Kanal kuzatuvchi bot ishga tushdi...")
    print("✅ Bot ishlamoqda. Kanalga admin qilib qo'shing!")
    app.run_polling()


if __name__ == "__main__":
    main()
