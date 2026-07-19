"""AU7 Music bot - sozlamalar."""

import os

# BotFather'dan olingan token
BOT_TOKEN = os.environ.get("MUSIC_BOT_TOKEN", "8854551892:***")

# Bot nomi (profil uchun)
BOT_NAME = "AU7 Music"

# Ovozli xabarni matnga o'girish uchun Gemini kaliti (LifeOS'dagi bilan bir xil)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# Admin IDlari (statistika ko'rish uchun)
ADMIN_IDS = [8750291173]

# Qidiruv natijalari soni
RESULTS_LIMIT = 5

# Kunlik top-10 soatda yuborish (0-23), masalan ertalab 9:00
DAILY_TOP_HOUR = 9
