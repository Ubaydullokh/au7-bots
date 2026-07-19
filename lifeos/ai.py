"""LifeOS AI - AI modul (Gemini multimodal)."""
import os
import time
import base64
import requests
from config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"

SYSTEM_PROMPT = (
    "Siz LifeOS AI nomli professional sun'iy intellekt yordamchisiz. "
    "Til: O'zbek. Ohang: Professional, samimiy, qisqa va tushunarli. "
    "Emoji ishlating. Har doim o'zbek tilida javob bering. "
    "Agar sizni kim yaratgan yoki kim yasagan deb so'rashsa, aniq shunday javob bering: "
    "'Meni @au7_dev muallif yaratdi. Professional AI yordamchi — @au7_dev'"
)


def _key():
    return GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")


def _post(payload):
    key = _key()
    if not key:
        return None
    last = None
    # Tez retry: 503/429 vaqtinchalik — kamroq kutamiz
    for attempt in range(2):  # 1 asosiy + 1 retry
        try:
            r = requests.post(f"{GEMINI_URL}?key={key}", json=payload, timeout=25)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            last = r.status_code
            if r.status_code in (503, 429, 500, 502):
                time.sleep(2)
                continue
            return None  # boshqa xato — fallback ga o'tamiz
        except Exception as e:
            last = e
            time.sleep(2)
            continue
    return None  # muvaffaqiyatsiz — fallback


def ask(prompt, system=SYSTEM_PROMPT):
    """Matnli savolga javob."""
    key = _key()
    if not key:
        return _fallback(prompt)
    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2000},
    }
    res = _post(payload)
    if res:
        return res
    return _fallback(prompt)  # Gemini band bo'lsa ham javob beramiz


def ask_image(prompt, image_bytes, mime="image/jpeg"):
    """Rasmni tahlil qilish / OCR."""
    if not _key():
        return "⚠️ Gemini API kaliti yo'q."
    b64 = base64.b64encode(image_bytes).decode()
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [
            {"text": prompt or "Bu rasmni tahlil qiling, matn bo'lsa o'qib bering (o'zbekcha)."},
            {"inline_data": {"mime_type": mime, "data": b64}},
        ]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 2000},
    }
    res = _post(payload)
    if res:
        return res
    return "🤖 Kechirasiz, AI xizmati hozir band. Rasm bir ozdan keyin qayta yuboring — tez tiklanadi."


def ask_audio(audio_bytes, mime="audio/ogg"):
    """Ovozli xabarni matnga aylantirish."""
    if not _key():
        return "⚠️ Gemini API kaliti yo'q."
    b64 = base64.b64encode(audio_bytes).decode()
    prompt = "Bu ovozli xabarni aniq matnga aylantiring (o'zbek tilida). Faqat transkripsiyani qaytaring."
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": mime, "data": b64}},
        ]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 2000},
    }
    res = _post(payload)
    if res:
        return res
    return "🤖 Kechirasiz, AI xizmati hozir band. Ovozli xabar bir ozdan keyin qayta yuboring."


def ask_pdf(pdf_bytes, prompt="Bu PDF faylni xulosa qiling (o'zbekcha, qisqa)."):
    """PDF faylni tahlil qilish."""
    if not _key():
        return "⚠️ Gemini API kaliti yo'q."
    b64 = base64.b64encode(pdf_bytes).decode()
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": "application/pdf", "data": b64}},
        ]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 4000},
    }
    res = _post(payload)
    if res:
        return res
    return "🤖 Kechirasiz, AI xizmati hozir band. PDF bir ozdan keyin qayta yuboring."


def _fallback(prompt):
    p = prompt.lower()
    if any(w in p for w in ["kim yarat", "kim yas", "kim qil", "yaratganing", "yasaganing", "creator", "who made", "who created"]):
        return "Meni @au7_dev muallif yaratdi. Professional AI yordamchi — @au7_dev"
    if any(w in p for w in ["salom", "assalom", "hi", "hello"]):
        return "👋 Assalomu alaykum! Men LifeOS AI yordamchisiman. Savolingizni yozing, yordam beraman."
    return (
        "🤖 LifeOS AI javobi.\n\n"
        f"Sizning so'rovingiz: {prompt[:200]}"
    )


if __name__ == "__main__":
    print(ask("Salom, nima qilyapsan?"))
