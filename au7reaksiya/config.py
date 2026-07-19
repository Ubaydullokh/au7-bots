"""Kanal kuzatuvchi bot - sozlamalar."""

import os

# Yangi bot tokeni (foydalanuvchi bergan)
BOT_TOKEN = os.environ.get("AU7REACTION_BOT_TOKEN", "8915572893:***")

# Kuzatiladigan kanal (end: @au7_projects)
CHANNEL_USERNAME = "@au7_projects"

# Kanalning ichki IDsi (get_chat orqali topiladi, keyinroq yangilanadi)
CHANNEL_ID = -1004230697001

# Admin IDlari (faqat ular ko'ra oladi)
ADMIN_IDS = [8750291173]

# Bot qo'yadigan emoji ro'yxati (turli xil bo'lsin)
EMOJIS = ["🔥", "👍", "❤️", "💡", "👏", "🚀", "💪", "✨", "🎉", "😍"]
