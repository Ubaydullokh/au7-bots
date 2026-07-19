"""AU7 Music - handlers."""
import asyncio
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import db
from config import ADMIN_IDS, RESULTS_LIMIT, BOT_NAME
import music
import stt
import download

USER_STATE = {}

# Kutilayotgan video linklar (user_id -> url)
PENDING_VIDEO = {}


def main_menu():
    kb = [
        [InlineKeyboardButton("🔍 Qidirish", switch_inline_query_current_chat="")],
        [InlineKeyboardButton("⭐ Sevimlilar", callback_data="fav"),
         InlineKeyboardButton("📜 Tarix", callback_data="history")],
        [InlineKeyboardButton("🔥 Kunlik Top-10", callback_data="daily"),
         InlineKeyboardButton("💡 Tavsiya", callback_data="suggest")],
        [InlineKeyboardButton("🎬 Video konvert", callback_data="video_help")],
        [InlineKeyboardButton("ℹ️ Ma'lumot", callback_data="about")],
    ]
    return InlineKeyboardMarkup(kb)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        u = update.effective_user
        db.add_user(u.id, u.full_name)
        USER_STATE[u.id] = "home"
        text = (
            f"🎵 Assalomu alaykum, {u.first_name}!\n\n"
            f"Men <b>{BOT_NAME}</b> — tekinga qo'shiq va video topuvchi botman.\n\n"
            "🎤 Ovozli xabar yuboring yoki matn yozing — men qo'shiqni topib beraman!\n"
            "🌍 Barcha tillardagi musiqa mavjud.\n"
            "🎬 Instagram / YouTube link yuborsangiz — oddiy yoki dumaloq (round) video qilib beraman!\n\n"
            "Quyidagilardan foydalaning:"
        )
        await update.message.reply_text(text, reply_markup=main_menu(), parse_mode="HTML")
    except Exception:
        try:
            await update.message.reply_text("🎵 Salom! Men AU7 Music. Qo'shiq izlang!")
        except Exception:
            pass


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    query = update.message.text.strip()
    if not query:
        return
    db.add_user(u.id, u.full_name)
    db.add_search_stat(query)
    await search_and_send(update, context, query, u.id)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    await update.message.reply_text("🎤 Ovozli xabarni tushunyapman...")
    # Faylni yuklab olish
    voice = update.message.voice
    file = await context.bot.get_file(voice.file_id)
    tmp_path = os.path.join(os.path.dirname(__file__), f"tmp_voice_{u.id}.ogg")
    await file.download_to_drive(tmp_path)
    try:
        with open(tmp_path, "rb") as f:
            audio_bytes = f.read()
        text = stt.voice_to_text(audio_bytes, voice.mime_type or "audio/ogg")
        if not text:
            await update.message.reply_text("❌ Ovozli xabarni tushunmadim. Matn yozing.")
            return
        await update.message.reply_text(f"🔎 Izlanmoqda: <b>{text}</b>", parse_mode="HTML")
        db.add_search_stat(text)
        await search_and_send(update, context, text, u.id)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


async def search_and_send(update, context, query, user_id):
    await update.message.reply_text("🔍 Qidiryapman...")
    results = music.search(query, RESULTS_LIMIT)
    if not results:
        await update.message.reply_text("❌ Hech narsa topilmadi. Boshqacha yozing.")
        return
    for title, url, duration in results:
        db.add_history(user_id, query, title, url)
        dur = music.format_duration(duration)
        fav = db.is_favorite(user_id, url)
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("▶️ Tinglash", url=url),
            InlineKeyboardButton("💾 Saqlash" if not fav else "✅ Saqlandi", callback_data=f"save|{url}|{title}"),
        ]])
        dur_text = f" ⏱ {dur}" if dur else ""
        try:
            await update.message.reply_text(
                f"🎵 <b>{title}</b>{dur_text}\n🔗 {url}",
                reply_markup=kb,
                parse_mode="HTML",
                disable_web_page_preview=True,
            )
        except Exception:
            pass


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    u = q.from_user
    data = q.data
    if data == "fav":
        rows = db.get_favorites(u.id)
        if not rows:
            await q.edit_message_text("⭐ Hali saqlamagansiz.")
            return
        text = "⭐ <b>Sevimlilaringiz:</b>\n\n"
        for i, (fid, title, url) in enumerate(rows[:15], 1):
            text += f"{i}. {title}\n🔗 {url}\n\n"
        await q.edit_message_text(text, parse_mode="HTML", disable_web_page_preview=True)
    elif data == "history":
        rows = db.get_history(u.id)
        if not rows:
            await q.edit_message_text("📜 Tarix bo'sh.")
            return
        text = "📜 <b>Oxirgi qidiruvlaringiz:</b>\n\n"
        for i, (title, url) in enumerate(rows[:15], 1):
            text += f"{i}. {title}\n🔗 {url}\n\n"
        await q.edit_message_text(text, parse_mode="HTML", disable_web_page_preview=True)
    elif data == "daily":
        rows = db.get_daily_top(10)
        if not rows:
            await q.edit_message_text("🔥 Bugun hali qidiruv yo'q.")
            return
        text = "🔥 <b>Kunlik Top-10:</b>\n\n"
        for i, (query, cnt) in enumerate(rows, 1):
            text += f"{i}. {query} — {cnt} marta\n"
        await q.edit_message_text(text, parse_mode="HTML")
    elif data == "suggest":
        sugg = db.get_user_suggestions(u.id)
        if not sugg:
            await q.edit_message_text("💡 Hali tavsiya yo'q. Avval qidiruv qiling.")
            return
        text = "💡 <b>Sizga yoqishi mumkin:</b>\n\n"
        for i, s in enumerate(sugg, 1):
            text += f"{i}. {s}\n"
        await q.edit_message_text(text, parse_mode="HTML")
    elif data == "about":
        await q.edit_message_text(
            f"🎵 <b>{BOT_NAME}</b>\n\n"
            "🎤 Ovozli va matn bilan qo'shiq topuvchi bot.\n"
            "🌍 Barcha tillar.\n\n"
            "👤 Muallif: @au7_dev\n📢 Kanal: @au7_projects",
            parse_mode="HTML",
        )
    elif data.startswith("save|"):
        _, url, title = data.split("|", 2)
        if not db.is_favorite(u.id, url):
            db.add_favorite(u.id, title, url)
            await q.answer("✅ Saqlandi!")
        else:
            await q.answer("✅ Allaqachon saqlangan")
    elif data == "video_help":
        await q.edit_message_text(
            "🎬 <b>Video konvert</b>\n\n"
            "Instagram yoki YouTube'dan link yuboring.\n"
            "Men sizga ikki variant taklif qilaman:\n"
            "📹 Oddiy video\n"
            "⭕ Dumaloq (round) video — Telegram status uchun\n\n"
            "Link yuboring!",
            parse_mode="HTML",
        )
    elif data.startswith("musfind|"):
        # Video ichidagi qo'shiqni musiqa sifatida qidirish
        title = data.split("|", 1)[1]
        db.add_search_stat(title)
        await q.edit_message_text(f"🎵 Qidiryapman: <b>{title}</b>", parse_mode="HTML")
        from telegram import InputMediaPhoto
        results = music.search(title, RESULTS_LIMIT)
        if not results:
            await q.message.reply_text("❌ Musiqa topilmadi.")
            await q.delete_message()
            return
        for t, u2, d in results:
            db.add_history(q.from_user.id, title, t, u2)
            dur = music.format_duration(d)
            fav = db.is_favorite(q.from_user.id, u2)
            kbr = InlineKeyboardMarkup([[
                InlineKeyboardButton("▶️ Tinglash", url=u2),
                InlineKeyboardButton("💾 Saqlash" if not fav else "✅ Saqlandi",
                                     callback_data=f"save|{u2}|{t}"),
            ]])
            dur_t = f" ⏱ {dur}" if dur else ""
            try:
                await q.message.reply_text(
                    f"🎵 <b>{t}</b>{dur_t}\n🔗 {u2}",
                    reply_markup=kbr, parse_mode="HTML",
                    disable_web_page_preview=True,
                )
            except Exception:
                pass
        await q.delete_message()
    elif data.startswith("vidfmt|"):
        # vidfmt|URL|round  yoki  vidfmt|URL|normal
        _, raw_url, fmt = data.split("|", 2)
        await q.edit_message_text("⏳ Yuklab olyapman...")
        path, err = download.download_video(raw_url)
        if not path:
            await q.edit_message_text(f"❌ {err}")
            return
        if fmt == "round":
            await q.edit_message_text("🔄 Dumaloq video ga o'giryapman...")
            out = download.to_round(path)
            if out:
                await context.bot.send_video_note(u.id, open(out, "rb"))
                await q.delete_message()
                # temp tozalash
                try:
                    os.remove(path); os.remove(out)
                except Exception:
                    pass
                return
            else:
                await q.edit_message_text("❌ Dumaloq video yasab bo'lmadi. Oddiy yuboraman.")
                fmt = "normal"
        if fmt == "normal":
            try:
                await context.bot.send_video(u.id, open(path, "rb"),
                                             caption="🎬 AU7 Music")
            except Exception as e:
                await q.edit_message_text(f"❌ Video yuborib bo'lmadi: {str(e)[:100]}")
            finally:
                try:
                    os.remove(path)
                except Exception:
                    pass
            try:
                await q.delete_message()
            except Exception:
                pass


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Instagram / YouTube link yuborilsa:
       - format tanlash tugmalarini chiqaradi
       - video ichidagi qo'shiq nomini topib, musiqani ham taklif qiladi
    """
    u = update.effective_user
    text = update.message.text.strip()
    if not ("instagram.com" in text or "youtu" in text or "tiktok.com" in text):
        return
    import re
    m = re.search(r"(https?://[^\s]+)", text)
    if not m:
        return
    url = m.group(1)
    # Qo'shiq nomini aniqlash (video sarlavhasidan)
    await update.message.reply_text("🔎 Video ma'lumotlarini o'qiyapman...")
    title = download.get_title(url)
    # Format tanlash tugmalari
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📹 Oddiy video", callback_data=f"vidfmt|{url}|normal"),
         InlineKeyboardButton("⭕ Dumaloq video", callback_data=f"vidfmt|{url}|round")],
    ])
    msg = "🎬 Video topildi! Qaysi formatda yuboray?\n"
    if title:
        msg += f"\n🎵 Video nomi: <b>{title}</b>"
        # Qo'shiq deb taxmin qilamiz — musiqa qidirish tugmasi
        kb.inline_keyboard.append([
            InlineKeyboardButton("🎵 Shu qo'shiqni top", callback_data=f"musfind|{title}")
        ])
    await update.message.reply_text(msg, reply_markup=kb, parse_mode="HTML")


async def daily_top_job(context: ContextTypes.DEFAULT_TYPE):
    """Har kuni kunlik top-10 ni barcha foydalanuvchilarga yuborish (qaytish sababi #1)."""
    rows = db.get_daily_top(10)
    if not rows:
        return
    text = "🔥 <b>Bugungi eng ko'p izlangan qo'shiqlar:</b>\n\n"
    for i, (query, cnt) in enumerate(rows, 1):
        text += f"{i}. {query} — {cnt} marta\n"
    text += "\n🎵 Yangi qo'shiq izlash uchun /start bosing!"
    # Barcha userlarga (cheklangan — faqat oxirgi 100 ta)
    conn = db.get_conn()
    c = conn.cursor()
    c.execute("SELECT telegram_id FROM users ORDER BY telegram_id DESC LIMIT 100")
    users = c.fetchall()
    conn.close()
    for (uid,) in users:
        try:
            await context.bot.send_message(uid, text, parse_mode="HTML")
        except Exception:
            pass
