"""Tabiiy til orqali xarajat/daromadni ajratib olish (o'zbek tili).

Misollar:
  "Bugun ovqatga 65000 ketdi"
  "Taksiga 18000 berdim"
  "250 ming telefon uchun to'ladim"
  "Bugun 40 ming ovqat va 15 ming qahva oldim"
  "Maosh oldim 5200000"
"""
import re
from config import CATEGORIES, INCOME_KEYWORDS

MULTIPLIERS = {
    "ming": 1e3, "min": 1e3,
    "mln": 1e6, "million": 1e6,
    "mlrd": 1e9, "milliard": 1e9,
}

# Har bir kategoriya uchun kalit so'zlar (kichik harf)
CATEGORY_KEYWORDS = {
    "Ovqat": ["ovqat", "taom", "non", "kafe", "restoran", "qahva", "kahva", "kofe",
              "pishloq", "gosht", "go'sht", "sabzavot", "market", "do'kon", "dokon",
              "mcdonalds", "kfc", "osh", "shashlik", "shorva", "pepsi", "cola", "sendvich"],
    "Transport": ["taksi", "taxi", "benzin", "yonilg'i", "yonilgi", "avtobus", "metro",
                  "mashina", "parking", "yoqilg'i", "aeroport", "poyezd", "samolyot"],
    "Internet": ["internet", "wifi", "vifi", "provayder", "4g", "uzmobile", "beeline",
                 "ucell", "mobiuz", "humans", "tarif", "simkarta"],
    "Kommunal": ["kommunal", "elektr", "svet", "gaz", "suv", "issiq", "chiqindi"],
    "Ijara": ["ijara", "kvartira", "uy", "xonadon"],
    "Sog'liq": ["sog'liq", "sogliq", "dori", "shifokor", "klinika", "dorixona",
                "tish", "tibbiy", "analiz"],
    "Ta'lim": ["ta'lim", "talim", "kurs", "maktab", "universitet", "kitob", "dars"],
    "Kiyim": ["kiyim", "koylak", "ko'ylak", "shim", "poyabzal", "krossovka", "libos"],
    "Texnika": ["texnika", "telefon", "laptop", "kompyuter", "planshet", "tv", "televizor",
                "noutbuk", "quloqchin", "kamera"],
    "O'yin-kulgi": ["kino", "o'yin", "oyin", "kinoteatr", "konsert", "dam olish",
                    "kechik", "bouling", "puskul"],
    "Oilaviy": ["oila", "farzand", "bola", "bolalar", "tug'ilgan", "tugulgan"],
    "Investitsiya": ["invest", "aksiya", "depozit", "kripta", "crypto", "valyuta",
                     "sarmoya", "foiz"],
}

# Daromad kalit so'zlari (config'dan keladi — faqat kuchli signalar)
INCOME_WORDS = [w.lower() for w in INCOME_KEYWORDS]

# Xarajatni aniqlovchi fe'llar (default xarajat bo'ladi, shuning uchun ixtiyoriy)
EXPENSE_WORDS = ["ketdi", "berdim", "to'ladim", "toladim", "sarfladim", "xarid",
                 "sotib", "xarajat", "sarf", "toldim", "tugadim"]

SEP = re.compile(r"\bva\b|hamda|\+|,|;|—| - | va ", re.IGNORECASE)


def _normalize_num(s: str) -> float:
    s = s.strip().replace(" ", "").replace(",", ".")
    # faqat raqam va bitta nuqta
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        return None
    return float(s)


def extract_amounts(text: str):
    """Matndan barcha miqdorni (ko'paytirgich bilan) ajratadi.
    Qaytaradi: [(pozitsiya, qiymat), ...]"""
    results = []
    pat = re.compile(r"(\d[\d  ]*(?:\.\d+)?|\d+(?:\.\d+)?)\s*(ming|min|mln|million|mlrd|milliard)?", re.IGNORECASE)
    for m in pat.finditer(text):
        num_str = m.group(1).replace(" ", "").replace(" ", "")
        mult = m.group(2)
        val = _normalize_num(num_str)
        if val is None:
            continue
        if mult:
            val *= MULTIPLIERS[mult.lower()]
        results.append((m.start(), val))
    return results


def detect_category(text: str) -> str:
    t = text.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        for kw in kws:
            if kw in t:
                return cat
    return "Boshqa"


def _clean_segment(seg: str) -> str:
    seg = seg.strip()
    seg = re.sub(r"\s+", " ", seg)
    return seg


def parse_message(text: str):
    """Xabarni tahlil qilib, xarajat/daromad ro'yxatini qaytaradi.
    Qaytaradi: [{'type','amount','category','description'}, ...]"""
    text = text.strip()
    if not text:
        return []

    # Daromadmi?
    is_income = any(w in text.lower() for w in INCOME_WORDS)

    # Bir nechta xarajat bo'lishi mumkin - segmentlarga bo'lamiz
    segments = [s for s in SEP.split(text) if s and s.strip()]
    if not segments:
        segments = [text]

    results = []
    for seg in segments:
        seg = _clean_segment(seg)
        if not seg:
            continue
        amounts = extract_amounts(seg)
        if not amounts:
            continue
        amount = amounts[0][1]  # birinchi miqdor
        # segment daromadmi?
        seg_income = is_income and any(w in seg.lower() for w in INCOME_WORDS)
        t_type = "income" if seg_income else "expense"
        category = "Boshqa" if t_type == "income" else detect_category(seg)
        results.append({
            "type": t_type,
            "amount": amount,
            "category": category,
            "description": seg,
        })
    return results


if __name__ == "__main__":
    tests = [
        "Bugun ovqatga 65000 ketdi",
        "Taksiga 18000 berdim",
        "250 ming telefon uchun to'ladim",
        "Bugun 40 ming ovqat va 15 ming qahva oldim",
        "Maosh oldim 5200000",
        "Internet uchun 89000 to'ladim",
        "2.5 mln depozitga qo'ydim",
        "Kommunalga 320000 va ovqatga 75000",
    ]
    for t in tests:
        print(f"\n>>> {t}")
        for r in parse_message(t):
            print("   ", r)
