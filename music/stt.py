"""AU7 Music - ovozli xabarni matnga o'girish (Gemini)."""
import base64
import requests
from config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"


def voice_to_text(audio_bytes, mime="audio/ogg"):
    """Ovozli xabarni matnga o'giradi. Qaytadi: str yoki None."""
    if not GEMINI_API_KEY:
        return None
    b64 = base64.b64encode(audio_bytes).decode("utf-8")
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "inline_data": {
                            "mime_type": mime,
                            "data": b64,
                        }
                    },
                    {
                        "text": "Bu ovozli xabarda aytilgan qo'shiq nomi yoki qo'shiqchi nomini "
                                "aniq ajratib oling va faqat qo'shiq nomini qaytaring. "
                                "Agar qo'shiq bo'lmasa, aytilgan matnni qaytaring. "
                                "Qo'shimcha so'z yozmang."
                    }
                ]
            }
        ]
    }
    try:
        r = requests.post(f"{GEMINI_URL}?key={GEMINI_API_KEY}", json=payload, timeout=30)
        if r.status_code == 200:
            return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        return None
    except Exception:
        return None
