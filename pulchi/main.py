"""Asosiy bot ishga tushirish fayli."""
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, filters,
)
import config
import db
import handlers as h
import notifications as nt

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    if config.TELEGRAM_BOT_TOKEN.startswith("BU_YERGA"):
        print("❌ XATO: config.py ichiga Telegram bot tokenini qo'ying!")
        return

    db.get_conn()  # bazani yaratish
    app = ApplicationBuilder().token(config.TELEGRAM_BOT_TOKEN).build()

    # Oddiy komandalar
    app.add_handler(CommandHandler("start", h.start))
    app.add_handler(CommandHandler("help", h.help_cmd))
    app.add_handler(CommandHandler("balance", h.balance))
    app.add_handler(CommandHandler("statistics", h.statistics))
    app.add_handler(CommandHandler("report", h.report))
    app.add_handler(CommandHandler("budget", h.budget))
    app.add_handler(CommandHandler("goal", h.goal_add))
    app.add_handler(CommandHandler("history", h.history))
    app.add_handler(CommandHandler("export", h.export_menu))
    app.add_handler(CommandHandler("settings", h.settings))
    app.add_handler(CommandHandler("stats", h.stats))

    # Conversation: qo'lda daromad/xarajat
    app.add_handler(ConversationHandler(
        entry_points=[CommandHandler("income", h.add_income), CommandHandler("expense", h.add_expense)],
        states={1: [MessageHandler(filters.TEXT & ~filters.COMMAND, h.add_manual)]},
        fallbacks=[],
    ))
    # Conversation: byudjet o'rnatish
    app.add_handler(ConversationHandler(
        entry_points=[],  # callback orqali boshlanadi
        states={1: [MessageHandler(filters.TEXT & ~filters.COMMAND, h.budget_set)]},
        fallbacks=[],
        name="budget_conv",
        persistent=False,
    ))

    # Callback'lar
    app.add_handler(CallbackQueryHandler(h.currency_set, pattern="^curset:"))
    app.add_handler(CallbackQueryHandler(h.settings_callback, pattern="^set:"))
    app.add_handler(CallbackQueryHandler(h.budget_callback, pattern="^bud:"))
    app.add_handler(CallbackQueryHandler(h.export_callback, pattern="^exp:"))
    app.add_handler(CallbackQueryHandler(h.reset_do, pattern="^reset:"))

    # Matnli xabarlar (oxirida)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, h.handle_message))

    # Eslatmalar (job_queue)
    jq = app.job_queue
    if jq:
        # Har kuni 21:00 (Toshkent) eslatma
        from datetime import time, timedelta
        remind_hour = (21 - config.TIMEZONE_OFFSET_HOURS) % 24
        jq.run_daily(nt.remind_expense, time(hour=remind_hour, minute=0))
        jq.run_daily(nt.weekly_summary, time(hour=(20 - config.TIMEZONE_OFFSET_HOURS) % 24, minute=0))
        # Oylik hisobot: har 30 kunda bir marta (PTB da run_monthly yo'q)
        jq.run_repeating(nt.monthly_report, interval=timedelta(days=30), first=time(hour=9, minute=0))

    logger.info("🤖 AI Money Manager ishga tushdi...")
    print("✅ Bot ishlamoqda. To'xtatish uchun Ctrl+C")
    app.run_polling()


if __name__ == "__main__":
    main()
