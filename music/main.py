"""AU7 Music - asosiy fayl."""
import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import db
import handlers
from config import BOT_TOKEN, DAILY_TOP_HOUR

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def main():
    db.init()
    app = Application.builder().token(BOT_TOKEN).build()

    # Buyruqlar
    app.add_handler(CommandHandler("start", handlers.start))

    # Inline tugmalar
    app.add_handler(CallbackQueryHandler(handlers.button))

    # Media handlerlari
    app.add_handler(MessageHandler(filters.VOICE, handlers.handle_voice))

    # Link handler (Instagram/YouTube) - matndan oldin tekshiriladi
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & (
            filters.Regex(r"instagram\.com|youtu|tiktok\.com")
        ),
        handlers.handle_link,
    ))

    # Matn (oxirida)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_text))

    # Kunlik top-10 job (qaytish sababi)
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        lambda: app.create_task(handlers.daily_top_job(app)),  # coroutine emas, task
        CronTrigger(hour=DAILY_TOP_HOUR, minute=0),
    )
    scheduler.start()

    print(f"🎵 {__import__('config').BOT_NAME} bot ishga tushdi...")
    print("✅ Bot tayyor. /start buyrug'ini yuboring!")
    app.run_polling()


if __name__ == "__main__":
    main()
