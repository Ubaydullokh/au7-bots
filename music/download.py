"""AU7 Music - video yuklab olish va round (dumaloq) video ga o'tkazish.

Instagram / YouTube link yuborilsa:
  - oddiy video (.mp4) qaytaradi
  - yoki round video (kvadrat 640x640, max 60s) qaytaradi
"""
import os
import sys
import subprocess
import tempfile


def _yt_dlp(url, out_path, fmt="mp4"):
    """yt-dlp orqali yuklab olish (Windows'da -m flag kerak)."""
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-f", "mp4[height<=720]/best[height<=720]",
        "-o", out_path,
        "--no-playlist",
        "--no-warnings",
        url,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        return None
    # topilgan faylni qaytarish
    base = out_path.replace("%(ext)s", "*")
    import glob
    files = glob.glob(base.replace("*", "*"))
    # oddiyroq qidirish
    d = os.path.dirname(out_path)
    ext = "mp4"
    cand = os.path.join(d, os.path.basename(out_path).replace("%(ext)s", ext))
    if os.path.exists(cand):
        return cand
    # boshqa top
    for f in os.listdir(d):
        if f.endswith((".mp4", ".webm", ".mkv")) and not f.startswith("round_"):
            return os.path.join(d, f)
    return None


def get_title(url):
    """Video sarlavhasini olish (qo'shiq nomini bilish uchun)."""
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--dump-json", "--no-warnings", "--no-playlist",
        url,
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        import json
        for line in r.stdout.strip().split("\n"):
            if line.strip():
                try:
                    d = json.loads(line)
                    return d.get("title", "")
                except Exception:
                    continue
    except Exception:
        pass
    return ""


def download_video(url):
    """Oddiy video yuklab olish. Qaytadi: (fayl_yo'li, nomi) yoki (None, xato)."""
    tmp = tempfile.gettempdir()
    out = os.path.join(tmp, "au7vid_%(id)s.%(ext)s")
    path = _yt_dlp(url, out)
    if not path:
        return None, "Yuklab bo'lmadi (link noto'g'ri yoki bloklangan)"
    name = os.path.splitext(os.path.basename(path))[0][:40]
    return path, name


def to_round(video_path, max_seconds=60):
    """Videoni kvadrat (640x640) round video ga o'tkazish.
    Qaytadi: fayl yo'li yoki None."""
    tmp = tempfile.gettempdir()
    out = os.path.join(tmp, f"round_{os.path.basename(video_path)}.mp4")
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-vf", "scale=640:640:force_original_aspect_ratio=increase,crop=640:640,setsar=1",
        "-t", str(max_seconds),
        "-c:v", "libx264", "-preset", "fast",
        "-c:a", "aac",
        "-movflags", "+faststart",
        out,
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            return out
    except Exception:
        pass
    return None
