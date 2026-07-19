"""LifeOS AI - handlers."""
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from telegram.ext import ContextTypes
import db
import ai
import nlp
from config import ADMIN_IDS, HOME_MENU, LANGUAGES

logger = __import__("logging").getLogger(__name__)

# Foydalanuvchi holati (qaysi modulda turibdi)
USER_STATE = {}

WEBAPP_URL = "https://remarkable-granita-fcc3b3.netlify.app/"

def main_menu():
    kb = [HOME_MENU[0]]  # birinchi qator
    # oxirgi qatorga web_app tugmasi
    menu_rows = list(HOME_MENU)
    menu_rows.append([{"text": "🚀 Ilovani ochish", "web_app": {"url": WEBAPP_URL}}])
    return ReplyKeyboardMarkup(menu_rows, resize_keyboard=True)
    return ReplyKeyboardMarkup(HOME_MENU, resize_keyboard=True)


def is_admin(uid):
    return uid in ADMIN_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        u = update.effective_user
        db.add_user(u.id, u.full_name)
        USER_STATE[u.id] = "home"
        # Profil ostida "Open" mini-app tugmasi (har safar /start da)
        try:
            await context.bot.set_chat_menu_button(
                chat_id=u.id,
                menu_button={"type": "web_app", "text": "Open", "web_app": {"url": WEBAPP_URL}},
            )
        except Exception:
            pass
        text = (
            "👋 Assalomu alaykum, " + (u.first_name or "") + "!\n\n"
            "🤖 LifeOS AI — shaxsiy AI yordamchingizga xush kelibsiz!\n\n"
            "Quyidagi bo'limlardan birini tanlang yoki to'g'ridan-to'g'ri yozing:"
        )
        await update.message.reply_text(text, reply_markup=main_menu())
    except Exception as e:
        # Xatolik bo'lsa ham minimal javob
        try:
            await update.message.reply_text("👋 Salom! LifeOS AI ga xush kelibsiz. /menu bosing.")
        except Exception:
            pass


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    USER_STATE[u.id] = "home"
    await update.message.reply_text("📋 Asosiy menyu:", reply_markup=main_menu())


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reply keyboard tugmalari va erkin matn."""
    u = update.effective_user
    db.add_user(u.id, u.full_name)
    text = update.message.text or ""
    state = USER_STATE.get(u.id, "home")

    # Menyu tugmalari
    if text == "🤖 AI Chat":
        USER_STATE[u.id] = "chat"
        await update.message.reply_text("🤖 AI Chat — savolingizni yozing, men javob beraman. (Chiqish: /menu)")
        return
    if text == "💰 Pulchi":
        USER_STATE[u.id] = "money"
        await money_menu(update, u.id)
        return
    if text == "📄 Hujjat":
        USER_STATE[u.id] = "document"
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("CV / Rezyume", callback_data="doc_cv"),
            InlineKeyboardButton("Ariza", callback_data="doc_app"),
        ], [
            InlineKeyboardButton("Shartnoma", callback_data="doc_contract"),
            InlineKeyboardButton("Tilxat", callback_data="doc_note"),
        ]])
        await update.message.reply_text("📄 Hujjat AI — nima kerak?", reply_markup=kb)
        return
    if text == "💻 Kod":
        USER_STATE[u.id] = "code"
        await update.message.reply_text("💻 Kodchi AI — kod yoki savolingizni yozing. Qaysi til? (Python, JS, HTML...)")
        return
    if text == "🌍 Tarjima":
        USER_STATE[u.id] = "translate"
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("UZ→EN", callback_data="tr_uz_en"),
            InlineKeyboardButton("EN→UZ", callback_data="tr_en_uz"),
            InlineKeyboardButton("RU→UZ", callback_data="tr_ru_uz"),
        ], [
            InlineKeyboardButton("UZ→RU", callback_data="tr_uz_ru"),
            InlineKeyboardButton("TR→UZ", callback_data="tr_tr_uz"),
        ]])
        await update.message.reply_text("🌍 Tarjima — tilni tanlang, keyin matn yuboring:", reply_markup=kb)
        return
    if text == "📚 O'qish":
        USER_STATE[u.id] = "study"
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("Matematika", callback_data="st_math"),
            InlineKeyboardButton("Ingliz tili", callback_data="st_en"),
            InlineKeyboardButton("Fizika", callback_data="st_phy"),
        ], [
            InlineKeyboardButton("Kimyo", callback_data="st_chem"),
            InlineKeyboardButton("Biologiya", callback_data="st_bio"),
        ]])
        await update.message.reply_text("📚 O'qituvchi AI — fan tanlang:", reply_markup=kb)
        return
    if text == "🖼 Rasm":
        USER_STATE[u.id] = "image"
        await update.message.reply_text("🖼 Rasm AI — rasm yuboring. Men tahlil qilaman, OCR qilaman, matn o'qiyman.")
        return
    if text == "🎤 Ovoz":
        USER_STATE[u.id] = "voice"
        await update.message.reply_text("🎤 Ovoz AI — ovozli xabar yuboring, men matnga aylantiraman.")
        return
    if text == "📅 Reja":
        USER_STATE[u.id] = "planner"
        await planner_menu(update, u.id)
        return
    if text == "📊 AI Tahlil":
        USER_STATE[u.id] = "detect"
        await update.message.reply_text("📊 AI Tahlil (Detektiv) — shubhali xabar havolasini yoki matn yuboring, firibgarlikni tekshiraman.")
        return
    if text == "📕 PDF":
        USER_STATE[u.id] = "pdf"
        await update.message.reply_text("📕 PDF AI — PDF fayl yuboring, xulosa chiqaraman.")
        return
    if text == "⚙️ Sozlamalar":
        await settings_menu(update, u.id)
        return

    # Modul ichidagi matn
    if state == "chat":
        await _ai_reply(update, u.id, "chat", text)
    elif state == "code":
        await _ai_reply(update, u.id, "code", "Kod yozish/yaxshilash so'rovi: " + text)
    elif state == "money":
        await handle_money_text(update, u.id, text)
    elif state == "translate":
        await _ai_reply(update, u.id, "translate", text)
    elif state == "study":
        await _ai_reply(update, u.id, "study", text)
    elif state == "detect":
        await _ai_reply(update, u.id, "detect", "Firibgarlik/dektiv tekshirish: " + text)
    elif state == "document":
        await _ai_reply(update, u.id, "document", text)
    elif state == "planner":
        db.add_todo(u.id, text)
        await update.message.reply_text("✅ Rejaga qo'shildi: " + text, reply_markup=main_menu())
        USER_STATE[u.id] = "home"
    else:
        # Default: AI chat
        await _ai_reply(update, u.id, "chat", text)


async def _ai_reply(update, uid, module, prompt):
    await update.message.chat.send_action("typing")
    resp = ai.ask(f"[{module}] {prompt}")
    db.add_history(uid, module, prompt, resp)
    await update.message.reply_text(resp)


# ===== Pulchi =====
async def money_menu(update, uid):
    income, expense = db.totals(uid)
    bal = income - expense
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("➕ Xarajat", callback_data="money_add_exp"),
        InlineKeyboardButton("➕ Daromad", callback_data="money_add_inc"),
    ], [
        InlineKeyboardButton("📊 Hisobot", callback_data="money_report"),
        InlineKeyboardButton("📋 Tarix", callback_data="money_list"),
    ]])
    text = (f"💰 Pulchi AI\n\n"
            f"💵 Balans: {bal:,.0f} so'm\n"
            f"📈 Daromad: {income:,.0f}\n"
            f"📉 Xarajat: {expense:,.0f}")
    await update.message.reply_text(text, reply_markup=kb)


async def handle_money_text(update, uid, text):
    parsed = nlp.parse_money(text)
    if not parsed:
        await update.message.reply_text("💡 Miqdorni yozing, masalan: 'Ovqatga 65000' yoki 'Maosh 5 mln'")
        return
    ttype, amount, category = parsed
    db.add_transaction(uid, ttype, amount, category, text)
    label = "Daromad ✅" if ttype == "income" else "Xarajat ❌"
    await update.message.reply_text(
        f"{label}\n💸 {amount:,.0f} so'm\n📁 {category}",
        reply_markup=main_menu(),
    )
    USER_STATE[uid] = "home"


# ===== Reja =====
async def planner_menu(update, uid):
    todos = db.get_todos(uid)
    text = "📅 Reja / To-Do:\n\n"
    if not todos:
        text += "Hali reja yo'q. Yozing, qo'shay."
    else:
        for i, (tid, t, done) in enumerate(todos[:20], 1):
            text += f"{'✅' if done else '⬜'} {t}\n"
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🗑 Tozalash", callback_data="plan_clear"),
    ]])
    await update.message.reply_text(text, reply_markup=kb)


# ===== Sozlamalar =====
async def settings_menu(update, uid):
    user = db.get_user(uid)
    lang = user[2] if user else "uz"
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🇺🇿 O'zbek", callback_data="set_lang_uz"),
        InlineKeyboardButton("🇷🇺 Rus", callback_data="set_lang_ru"),
        InlineKeyboardButton("🇬🇧 Eng", callback_data="set_lang_en"),
    ]])
    text = f"⚙️ Sozlamalar\n\n🌐 Til: {LANGUAGES.get(lang, lang)}\n👤 ID: {uid}"
    await update.message.reply_text(text, reply_markup=kb)


# ===== Inline callback =====
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    data = q.data

    if data == "money_add_exp":
        USER_STATE[uid] = "money"
        await q.edit_message_text("➕ Xarajat miqdorini yozing: masalan 'Ovqatga 65000'")
    elif data == "money_add_inc":
        USER_STATE[uid] = "money"
        await q.edit_message_text("➕ Daromad miqdorini yozing: masalan 'Maosh 5 mln'")
    elif data == "money_report":
        income, expense = db.totals(uid)
        bal = income - expense
        await q.edit_message_text(
            f"📊 Hisobot\n\n💵 Balans: {bal:,.0f} so'm\n📈 Daromad: {income:,.0f}\n📉 Xarajat: {expense:,.0f}"
        )
    elif data == "money_list":
        rows = db.get_transactions(uid, 10)
        if not rows:
            await q.edit_message_text("📋 Tarix bo'sh")
        else:
            t = "📋 So'nggi operatsiyalar:\n\n"
            for typ, amt, cat, note, dt in rows:
                icon = "➕" if typ == "income" else "➖"
                t += f"{icon} {amt:,.0f} {cat} — {dt}\n"
            await q.edit_message_text(t)
    elif data == "plan_clear":
        db.toggle_todo  # no-op, just for clarity
        import sqlite3
        conn = db.get_conn()
        conn.execute("DELETE FROM todos WHERE user_id=?", (uid,))
        conn.commit()
        conn.close()
        await planner_menu(q, uid) if False else await q.edit_message_text("🗑 Reja tozalandi")
    elif data.startswith("set_lang_"):
        lang = data.split("_")[-1]
        db.set_lang(uid, lang)
        await q.edit_message_text(f"✅ Til o'zgartirildi: {LANGUAGES.get(lang, lang)}")
    elif data.startswith("doc_"):
        kind = data[4:]
        USER_STATE[uid] = "document"
        names = {"cv": "CV / Rezyume", "app": "Ariza", "contract": "Shartnoma", "note": "Tilxat"}
        await q.edit_message_text(f"📄 {names.get(kind, 'Hujjat')} tayyorlash.\nMa'lumotlarni yozing (ism, lavozim, maqsad...):")
    elif data.startswith("st_"):
        kind = data[3:]
        USER_STATE[uid] = "study"
        await q.edit_message_text(f"📚 {kind} bo'yicha savolingizni yozing:")
    elif data.startswith("tr_"):
        parts = data[3:].split("_")
        src, dst = parts[0], parts[1]
        USER_STATE[uid] = "translate"
        context.user_data["tr_pair"] = (src, dst)
        await q.edit_message_text(f"🌍 {src.upper()} → {dst.upper()}\nTarjima qilinish matnni yuboring:")


# ===== Ovoz / Rasm / PDF (media) =====
async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.chat.send_action("typing")
    vf = await update.message.voice.get_file()
    data = await vf.download_as_bytearray()
    text = ai.ask_audio(bytes(data), mime="audio/ogg")
    db.add_history(uid, "voice", "[ovozli xabar]", text)
    await update.message.reply_text("🎤 Matn:\n\n" + text)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.chat.send_action("typing")
    pf = await update.message.photo[-1].get_file()
    data = await pf.download_as_bytearray()
    mode = context.user_data.get("image_mode", "tahlil")
    prompt = "Bu rasmni tahlil qiling" if mode == "tahlil" else "Bu rasmdagi matnni o'qing (OCR)"
    text = ai.ask_image(prompt, bytes(data), mime="image/jpeg")
    db.add_history(uid, "image", "[rasm]", text)
    await update.message.reply_text(text)


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    doc = update.message.document
    await update.message.chat.send_action("typing")
    df = await doc.get_file()
    data = await df.download_as_bytearray()
    if doc.mime_type == "application/pdf":
        text = ai.ask_pdf(bytes(data))
    else:
        text = "📄 Fayl qabul qilindi (" + (doc.file_name or doc.mime_type or "") + "). Hozircha faqat PDF tahlil qilinadi."
    db.add_history(uid, "pdf", "[fayl]", text)
    await update.message.reply_text(text)
