"""LifeOS AI - NLP yordamchilari (o'zbek tilida)."""
import re

# Pulchi uchun: miqdor ajratib olish (greedy)
AMOUNT_RE = re.compile(r"(\d[\d ]*(?:\.\d+)?|\d+(?:\.\d+)?)")


def parse_amount(text):
    """Matndan pul miqdorini ajratadi. '250 ming' -> 250000."""
    m = AMOUNT_RE.search(text.replace(" ", ""))
    if not m:
        return None
    amount = float(m.group(1))
    # Multipliers
    low = text.lower()
    if "mlrd" in low or "milliard" in low:
        amount *= 1e9
    elif "mln" in low or "million" in low:
        amount *= 1e6
    elif "ming" in low:
        amount *= 1e3
    return amount


# Kuchli daromad signali (oldim xato! qahva oldim = xarajat)
INCOME_WORDS = ["maosh", "daromad", "kirdim", "ish haqi", "pension", "stipendiya",
                "topdim", "avans", "bonus", "foyda", "kirdi", "olamn"]

# Xarajat kategoriyalari
CATEGORY_MAP = {
    "Ovqat": ["ovqat", "taom", "kafe", "restoran", "kofe", "qahva", "non", "pishloq", "kebab", "osh", "somsa"],
    "Transport": ["taksi", "avtobus", "metro", "benzin", "yonilg'i", "mashina", "yoqilg'i", "bilet"],
    "Uy": ["uy", "ijara", "kommunal", "svet", "gaz", "suv", "kvartira", "uy-joy"],
    "Sog'liq": ["dori", "shifokor", "klinika", "tish", "davolanish", "analiz"],
    "Kiyim": ["kiiym", "kiyim", "libos", "poyabzal", "krossovka", "ko'ylak"],
    "Ko'ngilochar": ["kino", "t.me", "o'yin", "kontsert", "park", "zal", "fitnes", "spa"],
    "Ta'lim": ["kitob", "kurs", "maktab", "universitet", "o'qish", "ta'lim", "dars"],
}


def parse_money(text):
    """Xarajat yoki daromadni aniqlaydi. Qaytaradi: (type, amount, category)."""
    low = text.lower()
    amount = parse_amount(text)
    if amount is None:
        return None
    # Daromadmi?
    is_income = any(w in low for w in INCOME_WORDS)
    ttype = "income" if is_income else "expense"
    # Kategoriya (daromadda Maosh birinchi)
    if is_income:
        category = "Maosh"
    else:
        category = None
        for cat, words in CATEGORY_MAP.items():
            if any(w in low for w in words):
                category = cat
                break
        if not category:
            category = "Boshqa"
    return ttype, amount, category


def detect_lang(text):
    """Qisqacha til aniqlash (tarjima uchun)."""
    cyr = sum(1 for c in text if "а" <= c.lower() <= "я")
    if cyr > len(text) * 0.3:
        return "ru"
    low = text.lower()
    if any(w in low for w in ["the", "is", "and", "hello", "my", "you"]):
        return "en"
    if any(w in low for w in ["ve", "bir", "bu", "ben", "merhaba"]):
        return "tr"
    if any(w in low for w in ["salom", "va", "men", "siz", "qanday"]):
        return "uz"
    return "uz"


if __name__ == "__main__":
    print(parse_money("Bugun ovqatga 65000 ketdi"))
    print(parse_money("Maoshdan 5 mln kirdim"))
    print(parse_money("Qahva oldim 25000"))
