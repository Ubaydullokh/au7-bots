"""AU7 Music - qidiruv va audio yuklab olish (yt-dlp)."""
import os
import sys
import subprocess
import tempfile
import re


def search(query, limit=5):
    """YouTube'dan qo'shiq qidirish. Natija: list of (title, url, duration)."""
    try:
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "--dump-json",
            "--no-playlist",
            "--flat-playlist",
            f"ytsearch{limit}:{query}",
        ]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
        results = []
        for line in out.stdout.strip().split("\n"):
            if not line.strip():
                continue
            try:
                import json
                data = json.loads(line)
                title = data.get("title", "Noma'lum")
                url = data.get("url") or data.get("webpage_url") or f"https://youtube.com/watch?v={data.get('id','')}"
                duration = data.get("duration") or 0
                results.append((title, url, duration))
            except Exception:
                continue
        return results
    except Exception as e:
        return []


def download_audio(url, max_seconds=60):
    """Qo'shiqning qisqa preview audio sini yuklab olish (mp3).
    Telegram orqali yuborish uchun 60 soniyagacha.
    Qaytadi: fayl yo'li yoki None."""
    tmp = tempfile.gettempdir()
    outtmpl = os.path.join(tmp, "au7music_%(id)s.%(ext)s")
    try:
        # 60 soniyadan oshmaydigan qismini olamiz (mualliflik huquqi uchun xavfsizroq)
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "--extract-audio",
            "--audio-format", "mp3",
            "--audio-quality", "5",
            "--postprocessor-args", "-t 60",  # faqat 60s
            "-o", outtmpl,
            url,
        ]
        subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        # Topilgan faylni topamiz
        for f in os.listdir(tmp):
            if f.startswith("au7music_") and f.endswith(".mp3"):
                return os.path.join(tmp, f)
        return None
    except Exception:
        return None


def format_duration(seconds):
    if not seconds:
        return ""
    m, s = divmod(int(seconds), 60)
    if m >= 60:
        h, m = divmod(m, 60)
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"
