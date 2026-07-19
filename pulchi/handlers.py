"""Bot komandalari va xabarlarni boshqarish."""
from datetime import date, timedelta
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup,
    KeyboardButton,
)
from telegram.ext import ContextTypes, ConversationHandler
import db
import nlp
from config import CATEGORIES, CURRENCIES, CURRENCY_SYMBOLS, LEVELS
import ai as ai_mod
import export as export_mod


# --- Yordamchi funksiyalar ---
def fmt(amount: float, cur: str) -> str:
    sym = CURRENCY_SYMBOLS.get(cur, "")
    return f"{amount:,.0f} {sym}".strip()


def main_menu():
    kb = [
        [KeyboardButton("💰 Balans"), KeyboardButton("📊 Statistika")],
        [KeyboardButton("🎯 Maqsadlar"), KeyboardButton("⚙️ Sozlamalar")],
        [KeyboardButton("📤 Eksport"), KeyboardButton("❓ Yordam")],
        [KeyboardButton("🔄 Qayta boshlash")],
    ]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)


def cat_keyboard():
    kb = [[InlineKeyboardButton(c, callback_data=f"cat:{c}") for c in CATEGORIES[i:i+3]]
          for i in range(0, len(CATEGORIES), 3)]
    return InlineKeyboardMarkup(kb)


# --- /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.ensure_user(user.id, user.full_name)
    text = (
        f"👋 Salom, {user.first_name}!\n\n"
        f"🤖 Men sizning aqlli moliyaviy yordamchingizman — *AI Money Manager*.\n\n"
        f"Xarajatlaringizni oddiy matn bilan yozib keting, masalan:\n"
        f"• `Bugun ovqatga 65000 ketdi`\n"
        f"• `Taksiga 18000 berdim`\n"
        f"• `Maosh oldim 5200000`\n\n"
        f"Men avtomatik ravishda miqdor, kategoriya va turini ajratib olaman.\n\n"
        f"Buyruqlar ro'yxati: /help"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())


# --- /help ---
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📚 *Bot buyruqlari:*\n\n"
        "/start — boshlash\n"
        "/balance — joriy balans\n"
        "/income — daromad qo'shish\n"
        "/expense — xarajat qo'shish\n"
        "/statistics — statistika\n"
        "/report — oylik AI hisobot\n"
        "/budget — byudjet o'rnatish\n"
        "/goal — tejamkorlik maqsadi\n"
        "/history — tarix\n"
        "/export — CSV/Excel/PDF\n"
        "/settings — sozlamalar\n\n"
        "💡 Yoki shunchaki xabaringizni yozing — men tushunaman!"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# --- Xarajat/Daromadni matndan ajratish ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.ensure_user(user.id, user.full_name)
    text = update.message.text
    u = db.get_user(user.id)
    cur = u.get("currency", "UZS") if u else "UZS"

    # Reply keyboard tugmalari
    if text == "💰 Balans":
        return await balance(update, context)
    if text == "📊 Statistika":
        return await statistics(update, context)
    if text == "🎯 Maqsadlar":
        return await goal_list(update, context)
    if text == "⚙️ Sozlamalar":
        return await settings(update, context)
    if text == "📤 Eksport":
        return await export_menu(update, context)
    if text == "❓ Yordam":
        return await help_cmd(update, context)
    if text == "🔄 Qayta boshlash":
        return await reset_confirm(update, context)

    parsed = nlp.parse_message(text)
    if not parsed:
        await update.message.reply_text(
            "😕 Xarajat yoki daromadni tushunolmadim. Masalan:\n"
            "`Ovqatga 65000 ketdi` yoki `Maosh oldim 5200000`",
            parse_mode="Markdown",
        )
        return

    saved = []
    for p in parsed:
        db.add_transaction(user.id, p["type"], p["amount"], p["category"], p["description"])
        emoji = "💸" if p["type"] == "expense" else "💰"
        saved.append(f"{emoji} {p['category']}: {fmt(p['amount'], cur)}")

    # Overspending tekshirish
    warn = ai_mod.overspending_check(user.id, (u or {}).get("daily_budget") or 0)
    msg = "✅ Saqlandi:\n" + "\n".join(saved)
    if warn:
        msg += "\n\n" + warn
    await update.message.reply_text(msg, reply_markup=main_menu())


# --- /balance ---
async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    db.ensure_user(tg_id, update.effective_user.full_name)
    u = db.get_user(tg_id)
    cur = u.get("currency", "UZS")
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    inc = db.total_by_type(tg_id, "income", month_start, today.isoformat())
    exp = db.total_by_type(tg_id, "expense", month_start, today.isoformat())
    bal = inc - exp
    text = (
        f"💰 *Joriy oy balansi*\n\n"
        f"💵 Daromad: {fmt(inc, cur)}\n"
        f"💸 Xarajat: {fmt(exp, cur)}\n"
        f"📈 Balans: {fmt(bal, cur)}\n\n"
        f"🔮 Oy oxiri bashorati:\n{ai_mod.predict_month_end(tg_id)}"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# --- /statistics ---
async def statistics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    u = db.get_user(tg_id) or {}
    cur = u.get("currency", "UZS")
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    exp = db.total_by_type(tg_id, "expense", month_start, today.isoformat())
    cats = db.category_breakdown(tg_id, month_start, today.isoformat())
    avg = exp / max((today.day), 1)
    text = f"📊 *Shu oy statistikasi*\n\n💸 Jami xarajat: {fmt(exp, cur)}\n📅 Kunlik o'rtacha: {fmt(avg, cur)}\n\n🔝 Kategoriyalar:\n"
    if cats:
        for c, s in cats[:5]:
            text += f"  • {c}: {fmt(s, cur)}\n"
    else:
        text += "  (ma'lumot yo'q)"
    await update.message.reply_text(text, parse_mode="Markdown")


# --- /report (AI) ---
async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    await update.message.reply_text("🤖 Tahlil tayyorlanmoqda...")
    text = ai_mod.analyze_month(tg_id)
    await update.message.reply_text(text)


# --- /budget ---
async def budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [InlineKeyboardButton("Kunlik", callback_data="bud:daily"),
         InlineKeyboardButton("Haftalik", callback_data="bud:weekly"),
         InlineKeyboardButton("Oylik", callback_data="bud:monthly")],
    ]
    await update.message.reply_text(
        "📋 Qaysi byudjetni o'rnatmoqchisiz? Miqdorni keyin yozing (masalan: 100000).",
        reply_markup=InlineKeyboardMarkup(kb),
    )


BUDGET_FIELD = {}

async def budget_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    field = q.data.split(":")[1]
    BUDGET_FIELD[q.from_user.id] = field
    label = {"daily": "kunlik", "weekly": "haftalik", "monthly": "oylik"}[field]
    await q.message.reply_text(f"{label.capitalize()} byudjet miqdorini yozing (faqat raqam):")
    return 1


async def budget_set(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    field = BUDGET_FIELD.get(tg_id, "monthly")
    try:
        val = float(update.message.text.replace(" ", ""))
    except ValueError:
        await update.message.reply_text("❌ Faqat raqam kiriting.")
        return ConversationHandler.END
    db.update_user(tg_id, **{f"{field}_budget": val})
    label = {"daily": "Kunlik", "weekly": "Haftalik", "monthly": "Oylik"}[field]
    await update.message.reply_text(f"✅ {label} byudjet: {fmt(val, db.get_user(tg_id).get('currency','UZS'))}")
    return ConversationHandler.END


# --- /goal ---
async def goal_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    goals = db.get_goals(tg_id)
    if not goals:
        await update.message.reply_text(
            "🎯 Hali maqsad qo'shmagansiz. Qo'shish uchun: /goal <nomi> <miqdor>\n"
            "Masalan: `/goal Telefon 15000000`",
            parse_mode="Markdown",
        )
        return
    text = "🎯 *Sizning maqsadlaringiz:*\n\n"
    for g in goals:
        pct = (g["current_amount"] / g["target_amount"] * 100) if g["target_amount"] else 0
        text += f"• {g['goal_name']}: {fmt(g['current_amount'], 'UZS')} / {fmt(g['target_amount'], 'UZS')} ({pct:.0f}%)\n"
    await update.message.reply_text(text, parse_mode="Markdown")


async def goal_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Ishlatish: /goal <nomi> <miqdor>\nMasalan: `/goal Telefon 15000000`", parse_mode="Markdown")
        return
    name = args[0]
    try:
        target = float(args[1].replace(" ", ""))
    except ValueError:
        await update.message.reply_text("Miqdor noto'g'ri.")
        return
    db.add_goal(update.effective_user.id, name, target)
    await update.message.reply_text(f"✅ Maqsad qo'shildi: {name} — {fmt(target, 'UZS')}")


# --- /history ---
async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    u = db.get_user(tg_id) or {}
    cur = u.get("currency", "UZS")
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    rows = db.get_range(tg_id, month_start, today.isoformat())[:15]
    if not rows:
        await update.message.reply_text("📭 Hali yozuvlar yo'q.")
        return
    text = "📜 *So'nggi yozuvlar:*\n\n"
    for r in rows:
        emoji = "💸" if r["type"] == "expense" else "💰"
        text += f"{emoji} {r['date']} | {r['category']}: {fmt(r['amount'], cur)}\n"
    await update.message.reply_text(text, parse_mode="Markdown")


# --- /export ---
async def export_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [InlineKeyboardButton("CSV", callback_data="exp:csv"),
         InlineKeyboardButton("Excel", callback_data="exp:excel"),
         InlineKeyboardButton("PDF", callback_data="exp:pdf")],
    ]
    await update.message.reply_text("📤 Qaysi formatda eksport qilamiz?", reply_markup=InlineKeyboardMarkup(kb))


async def export_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    fmt_type = q.data.split(":")[1]
    tg_id = q.from_user.id
    if fmt_type == "csv":
        path = export_mod.export_csv(tg_id)
    elif fmt_type == "excel":
        path = export_mod.export_excel(tg_id)
        if not path:
            await q.message.reply_text("Excel kutubxonasi o'rnatilmagan. CSV ishlating.")
            return
    elif fmt_type == "pdf":
        path = export_mod.export_pdf(tg_id)
        if not path:
            await q.message.reply_text("PDF kutubxonasi o'rnatilmagan. CSV ishlating.")
            return
    await context.bot.send_document(chat_id=tg_id, document=open(path, "rb"))


# --- /settings ---
SETTINGS_STATE = {}
async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    u = db.get_user(tg_id) or {}
    cur = u.get("currency", "UZS")
    kb = [
        [InlineKeyboardButton(f"Valyuta: {cur}", callback_data="set:cur")],
        [InlineKeyboardButton("Kunlik eslatma", callback_data="set:rem")],
    ]
    text = (
        f"⚙️ *Sozlamalar*\n\n"
        f"👤 Ism: {u.get('fullname', '-')}\n"
        f"💱 Valyuta: {cur}\n"
        f"📅 Kunlik byudjet: {fmt(u.get('daily_budget') or 0, cur)}\n"
        f"📆 Oylik byudjet: {fmt(u.get('monthly_budget') or 0, cur)}\n"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))


async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    action = q.data.split(":")[1]
    if action == "cur":
        kb = [[InlineKeyboardButton(c, callback_data=f"curset:{c}") for c in CURRENCIES[i:i+2]]
              for i in range(0, len(CURRENCIES), 2)]
        await q.message.reply_text("Valyutani tanlang:", reply_markup=InlineKeyboardMarkup(kb))
    elif action == "rem":
        await q.message.reply_text("Kunlik eslatma soatini yozing (0-23):")


async def currency_set(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    cur = q.data.split(":")[1]
    db.update_user(q.from_user.id, currency=cur)
    await q.message.reply_text(f"✅ Valyuta o'zgartirildi: {cur}")


# --- income / expense qo'shish (qo'lda) ---
async def add_income(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Daromad miqdorini yozing (va istasangiz tavsif):\nMasalan: `5200000 Maosh`", parse_mode="Markdown")
    context.user_data["add_type"] = "income"
    return 1


async def add_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Xarajat miqdorini yozing (va istasangiz tavsif):\nMasalan: `65000 Ovqat`", parse_mode="Markdown")
    context.user_data["add_type"] = "expense"
    return 1


async def add_manual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    u = db.get_user(tg_id) or {}
    cur = u.get("currency", "UZS")
    t = update.message.text.split()
    try:
        amount = float(t[0].replace(" ", ""))
    except (ValueError, IndexError):
        await update.message.reply_text("❌ Noto'g'ri. Faqat raqam bilan boshlang.")
        return ConversationHandler.END
    desc = " ".join(t[1:]) if len(t) > 1 else ""
    ttype = context.user_data.get("add_type", "expense")
    cat = "Boshqa" if ttype == "income" else nlp.detect_category(desc or "")
    db.add_transaction(tg_id, ttype, amount, cat, desc)
    emoji = "💰" if ttype == "income" else "💸"
    await update.message.reply_text(f"{emoji} Saqlandi: {fmt(amount, cur)}")
    return ConversationHandler.END


# --- Qayta boshlash ---
async def reset_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Ha, hammasini o'chir", callback_data="reset:yes"),
         InlineKeyboardButton("❌ Yo'q, bekor qil", callback_data="reset:no")],
    ])
    await update.message.reply_text(
        "⚠️ *Diqqat!* Barcha ma'lumotlaringiz o'chiriladi:\n"
        "• Barcha xarajat va daromadlar\n"
        "• Tejamkorlik maqsadlari\n"
        "• Byudjet sozlamalari\n\n"
        "Ishonchingiz komilmi?",
        parse_mode="Markdown",
        reply_markup=kb,
    )


# --- /stats (faqat admin) ---
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from config import ADMIN_IDS
    tg_id = update.effective_user.id
    if tg_id not in ADMIN_IDS:
        await update.message.reply_text("❌ Bu buyruq faqat adminko'ra oladi.")
        return
    ids = db.distinct_users()
    n_users = len(ids)
    c = db.get_conn()
    total_tx = c.execute("SELECT COUNT(*) AS n FROM transactions").fetchone()["n"]
    total_exp = c.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='expense'").fetchone()[0]
    total_inc = c.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='income'").fetchone()[0]

    text = (
        f"📊 *Bot statistikasi*\n\n"
        f"👥 Jami foydalanuvchilar: {n_users}\n"
        f"📝 Jami tranzaksiyalar: {total_tx}\n"
        f"💸 Jami xarajatlar: {total_exp:,.0f} so'm\n"
        f"💰 Jami daromadlar: {total_inc:,.0f} so'm\n\n"
        f"👤 *Foydalanuvchilar ro'yxati:*\n"
    )
    # Har bir foydalanuvchi haqida ma'lumot olish
    for uid in ids:
        try:
            chat = await context.bot.get_chat(uid)
            name = chat.full_name or "-"
            uname = f"@{chat.username}" if chat.username else "(username yo'q)"
            text += f"  • {name} ({uname}) — ID: {uid}\n"
        except Exception:
            text += f"  • (ma'lumot olinmadi) — ID: {uid}\n"

    await update.message.reply_text(text, parse_mode="Markdown")


# --- Qayta boshlash (tozalash) ---
async def reset_do(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    action = q.data.split(":")[1]
    if action == "no":
        await q.message.reply_text("✅ Bekor qilindi. Ma'lumotlaringiz saqlanib qoldi.")
        return
    tg_id = q.from_user.id
    db.clear_user_data(tg_id)
    await q.message.reply_text(
        "🔄 Barcha ma'lumotlar tozalandi! Bot noldan boshlandi.\n\n"
        "Yangi xarajat yozish uchun matn yozing, masalan:\n"
        "`Ovqatga 65000 ketdi`",
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )
