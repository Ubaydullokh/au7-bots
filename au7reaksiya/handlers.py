"""Kanal kuzatuvchi bot - handlers."""
import asyncio
import random
from telegram import Update, ReactionTypeEmoji
from telegram.ext import ContextTypes
import db
from config import ADMIN_IDS, CHANNEL_USERNAME, CHANNEL_ID, EMOJIS

logger = __import__("logging").getLogger(__name__)

# Kanalga yuborilgan oxirgi post ID (qo'lda reaksiya uchun)
_last_post = {}


def _is_target_channel(chat) -> bool:
    """Berilgan chat bizning kuzatilayotgan kanal ekanligini tekshiradi."""
    if not chat:
        return False
    # Asosiy tekshiruv: kanal IDsi bo'yicha (eng ishonchli)
    if str(chat.id) == str(CHANNEL_ID):
        return True
    # Qo'shimcha: username bo'yicha
    if chat.username:
        return f"@{chat.username}".lower() == CHANNEL_USERNAME.lower()
    return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        f"📡 {CHANNEL_USERNAME} kanal kuzatuvchi bot\n\n"
        "Men kanaldagi reaksiyalarni kuzataman va yangi postlarga o'zim reaksiya qo'yaman.\n\n"
        "👤 Muallif: @au7_dev\n"
        "📢 Kanal: @au7_projects\n\n"
        "Admin buyruqlari:\n"
        "/reactions - so'nggi reaksiyalar\n"
        "/top - eng ko'p bosilgan emojilar\n"
        "/topusers - eng faol foydalanuvchilar\n"
        "/stats - umumiy statistika\n"
        "/react 👍 - oxirgi postga reaksiya"
    )
    await update.message.reply_text(text)


async def reactions_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Faqat admin.")
        return
    rows = db.all_reactions(300)
    if not rows:
        await update.message.reply_text("📭 Hali reaksiya yo'q.")
        return
    text = f"📋 Barcha reaksiyalar ({len(rows)} ta):\n\n"
    for r in rows:
        user_id, username, full_name, message_id, emoji, action, date = r
        act = "➕" if action == "add" else "➖"
        who = full_name or username or f"ID:{user_id}"
        if username:
            who += f" (@{username})"
        text += (
            f"{act} {emoji} - {who}\n"
            f"   📌 Post #{message_id} | 🕒 {date}\n"
        )
    if len(text) > 4000:
        text = text[:4000] + "\n\n... (yana bor, /reactions yana yozib ko'ring)"
    await update.message.reply_text(text)


async def top_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Faqat admin.")
        return
    emojis = db.top_emojis()
    if not emojis:
        await update.message.reply_text("📭 Hali reaksiya yo'q.")
        return
    text = "🏆 Eng ko'p bosilgan emojilar:\n\n"
    for e, n in emojis:
        text += f"{e} - {n} marta\n"
    await update.message.reply_text(text)


async def top_users_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Faqat admin.")
        return
    users = db.top_users()
    if not users:
        await update.message.reply_text("📭 Hali reaksiya yo'q.")
        return
    text = "👑 Eng faol foydalanuvchilar:\n\n"
    for name, uname, n in users:
        u = f"@{uname}" if uname else (name or "?")
        text += f"• {u} - {n} ta reaksiya\n"
    await update.message.reply_text(text)


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Faqat admin.")
        return
    total = db.total_reactions()
    emojis = db.top_emojis(1)
    top_e = emojis[0] if emojis else ("—", 0)
    text = (
        f"📊 Umumiy statistika\n\n"
        f"📝 Jami reaksiyalar: {total}\n"
        f"🔝 Eng ko'p emoji: {top_e[0]} ({top_e[1]} marta)\n"
    )
    await update.message.reply_text(text)


async def on_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kanalga yangi post chiqsa, bot o'zi reaksiya qo'yadi."""
    cp = update.channel_post
    if not cp:
        return
    if not _is_target_channel(cp.chat):
        return
    _last_post[str(cp.chat.id)] = cp.message_id
    emoji = random.choice(EMOJIS)
    try:
        await context.bot.set_message_reaction(
            chat_id=cp.chat.id,
            message_id=cp.message_id,
            reaction=[ReactionTypeEmoji(emoji)],
        )
        logger.info(f"Avto-reaksiya qo'yildi: {emoji} -> post {cp.message_id}")
    except Exception as e:
        logger.warning(f"Reaksiya qo'yilmadi: {e}")


async def react_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Qo'lda reaksiya. /react 👍"""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Faqat admin.")
        return
    args = context.args
    if not args:
        await update.message.reply_text(
            "Foydalanish:\n/react 👍 - oxirgi postga reaksiya"
        )
        return
    emoji = args[-1]
    chat_id = CHANNEL_ID
    msg_id = _last_post.get(str(CHANNEL_ID))
    if not msg_id:
        await update.message.reply_text("❌ Oxirgi post topilmadi.")
        return
    try:
        await context.bot.set_message_reaction(
            chat_id=chat_id, message_id=msg_id, reaction=[ReactionTypeEmoji(emoji)]
        )
        await update.message.reply_text(f"✅ {emoji} qo'yildi! Post #{msg_id}")
    except Exception as e:
        await update.message.reply_text(f"❌ Xato: {e}")


async def on_reaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kanalda reaksiya bo'lganda ishlaydi."""
    r = update.message_reaction
    if not r:
        return
    if not _is_target_channel(r.chat):
        return

    user = r.user
    uid = user.id if user else None
    uname = user.username if user else None
    fname = user.full_name if user else None

    old = set(r.old_reaction or [])
    new = set(r.new_reaction or [])

    added = new - old
    removed = old - new

    for e in added:
        db.add_reaction(uid, uname, fname, r.chat.id, r.message_id, e, "add")
    for e in removed:
        db.add_reaction(uid, uname, fname, r.chat.id, r.message_id, e, "remove")
