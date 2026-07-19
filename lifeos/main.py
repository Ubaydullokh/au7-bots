"""LifeOS AI - asosiy fayl."""
import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
import db
import handlers
from config import BOT_TOKEN

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def main():
    db.init()
    app = Application.builder().token(BOT_TOKEN).build()

    # Buyruqlar
    app.add_handler(CommandHandler("start", handlers.start))
    app.add_handler(CommandHandler("menu", handlers.menu))

    # Inline tugmalar
    app.add_handler(CallbackQueryHandler(handlers.button))

    # Media handlerlari
    app.add_handler(MessageHandler(filters.VOICE, handlers.handle_voice))
    app.add_handler(MessageHandler(filters.PHOTO, handlers.handle_photo))
    app.add_handler(MessageHandler(filters.Document.ALL, handlers.handle_document))

    # Matn (oxirida, buyruqlarni olmasligi uchun)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_text))

    print("🚀 LifeOS AI bot ishga tushdi...")
    print("✅ Bot tayyor. /start buyrug'ini yuboring!")
    app.run_polling()


if __name__ == "__main__":
    main()
