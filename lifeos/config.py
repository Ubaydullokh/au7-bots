"""LifeOS AI - sozlamalar."""

import os

# Bot tokeni (foydalanuvchi bergan)
BOT_TOKEN = os.environ.get("LIFEOS_BOT_TOKEN", "8987100422:***")

# Admin IDlari
ADMIN_IDS = [8750291173]

# Asosiy til
DEFAULT_LANG = "uz"

# Gemini API kaliti
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# Qo'llab-quvvatlanadigan tillar (tarjima uchun)
LANGUAGES = {
    "uz": "O'zbek",
    "en": "Ingliz",
    "ru": "Rus",
    "tr": "Turk",
    "ar": "Arab",
    "fr": "Fransuz",
    "de": "Nemis",
    "es": "Ispan",
    "zh": "Xitoy",
    "ja": "Yapon",
    "ko": "Koreys",
    "hi": "Hind",
    "fa": "Fors",
    "it": "Italyan",
    "pt": "Portugal",
}

# Asosiy menyu tugmalari
HOME_MENU = [
    ["🤖 AI Chat", "💰 Pulchi"],
    ["📄 Hujjat", "💻 Kod"],
    ["🌍 Tarjima", "📚 O'qish"],
    ["🖼 Rasm", "🎤 Ovoz"],
    ["📅 Reja", "📊 AI Tahlil"],
    ["⚙️ Sozlamalar", "📕 PDF"],
]

# Modullar ro'yxati
MODULES = {
    "chat": "🤖 AI Chat",
    "money": "💰 Pulchi",
    "document": "📄 Hujjat",
    "code": "💻 Kod",
    "translate": "🌍 Tarjima",
    "study": "📚 O'qish",
    "image": "🖼 Rasm",
    "voice": "🎤 Ovoz",
    "planner": "📅 Reja",
    "pdf": "📕 PDF",
    "detect": "📊 AI Tahlil",
    "settings": "⚙️ Sozlamalar",
}

# Pulchi kategoriyalari
EXPENSE_CATEGORIES = ["Ovqat", "Transport", "Uy", "Sog'liq", "Kiyim", "Ko'ngilochar", "Ta'lim", "Boshqa"]
INCOME_CATEGORIES = ["Maosh", "Biznes", "Stipendiya", "Pension", "Sovg'a", "Boshqa"]

# Valyuta
CURRENCY = "so'm"
