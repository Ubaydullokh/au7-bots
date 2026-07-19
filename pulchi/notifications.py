"""Eslatmalar va avtomatik digest (job_queue orqali)."""
from datetime import datetime, timedelta, date
import db
import ai as ai_mod
from config import TIMEZONE_OFFSET_HOURS


def remind_expense(context):
    """Har kuni foydalanuvchilarga xarajat yozish eslatmasi."""
    bot = context.bot
    today = date.today().isoformat()
    for uid in db.distinct_users():
        rows = db.get_transactions(uid, d=today)
        if not rows:
            try:
                bot.send_message(
                    chat_id=uid,
                    text="🔔 Kunlik eslatma: Bugun xarajatlaringizni yozib qo'ydingizmi?\n"
                         "Masalan: `Ovqatga 65000 ketdi`",
                    parse_mode="Markdown",
                )
            except Exception:
                pass


def weekly_summary(context):
    bot = context.bot
    today = date.today()
    week_start = (today - timedelta(days=7)).isoformat()
    for uid in db.distinct_users():
        exp = db.total_by_type(uid, "expense", week_start, today.isoformat())
        inc = db.total_by_type(uid, "income", week_start, today.isoformat())
        try:
            bot.send_message(
                chat_id=uid,
                text=f"📊 *Haftalik xulosa:*\n💸 Xarajat: {exp:,.0f}\n💰 Daromad: {inc:,.0f}",
                parse_mode="Markdown",
            )
        except Exception:
            pass


def monthly_report(context):
    bot = context.bot
    for uid in db.distinct_users():
        try:
            text = ai_mod.analyze_month(uid)
            tip = ai_mod.daily_tip(uid)
            bot.send_message(chat_id=uid, text="📅 Oylik hisobot:\n" + text + "\n\n" + tip)
        except Exception:
            pass
