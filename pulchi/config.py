"""Sozlamalar va konfiguratsiya."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# --- Telegram bot tokeni ---
# BotFather dan olingan tokenni shu yerga qo'ying yoki
# TELEGRAM_BOT_TOKEN muhit o'zgaruvchisiga o'rnating.
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "8642096868:AAEAv4phV9SUsXoLD1anvVFH0NOWeodAFAQ")

# --- Gemini API kaliti (AI tahlil uchun) ---
# Bo'sh bo'lsa, bot oddiy (aqlsiz) tahlil rejimida ishlaydi.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# --- Baza va fayllar ---
DB_PATH = BASE_DIR / "finance.db"
EXPORT_DIR = BASE_DIR / "exports"
EXPORT_DIR.mkdir(exist_ok=True)

# --- Valyutalar ---
CURRENCIES = ["UZS", "USD", "EUR", "RUB"]
CURRENCY_SYMBOLS = {"UZS": "so'm", "USD": "$", "EUR": "€", "RUB": "₽"}

# --- Xarajat kategoriyalari ---
CATEGORIES = [
    "Ovqat", "Transport", "Internet", "Kommunal", "Ijara", "Sog'liq",
    "Ta'lim", "Kiyim", "Texnika", "O'yin-kulgi", "Oilaviy", "Investitsiya", "Boshqa",
]

# --- Daromad/dedlar uchun kalit so'zlar ---
INCOME_KEYWORDS = ["maosh", "daromad", "kirdim", "oldim", "olib keldim", "ish haqi", "pension", "stipendiya", "topdim"]

# --- O'yinlashtirish (gamification) ---
BADGES = [
    "7 kun xarajat yozdi",
    "30 kun ketma-ket foydalandi",
    "Birinchi 1 million tejadi",
    "Budjetdan oshmadi",
    "Moliyaviy intizom ustasi",
]
LEVELS = ["Beginner", "Saver", "Smart Saver", "Investor", "Financial Master"]

# --- Daromad/Daromad kalit so'zlari (faqat kuchli signalar!) ---
# "oldim" olib tashlandi, chunki u "qahva oldim" kabi xarajatlarda ham uchraydi.
INCOME_KEYWORDS = ["maosh", "daromad", "kirdim", "ish haqi", "pension",
                   "stipendiya", "topdim", "avans", "bonus", "foyda"]

# --- Til/ton ---
LANGUAGE = "Uzbek"
TONE = "Friendly, professional, motivational"

# --- Admin ID lar (faqat ular /stats ko'ra oladi) ---
# O'zingizning Telegram ID'ingizni shu ro'yxatga qo'shing.
# ID ni @userinfobot orqali bilib olishingiz mumkin.
ADMIN_IDS = [8750291173]

# --- Eslatmalar vaqti (GMT+5 Toshkent, UTC offset) ---
TIMEZONE_OFFSET_HOURS = 5
