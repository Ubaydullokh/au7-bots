"""AI tahlil moduli (Gemini). Kalit bo'lmasa oddiy fallback ishlaydi."""
import os
import urllib.request
import json
from datetime import date, timedelta
import db
from config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"


def _gemini_call(prompt: str, timeout: int = 20) -> str:
    if not GEMINI_API_KEY:
        return None
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        f"{GEMINI_URL}?key={GEMINI_API_KEY}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        return out["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"[AI xatolik: {e}]"


def _stats_text(tg_id: int) -> str:
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    last_month_end = (today.replace(day=1) - timedelta(days=1))
    last_month_start = last_month_end.replace(day=1).isoformat()
    week_start = (today - timedelta(days=7)).isoformat()

    exp_this_month = db.total_by_type(tg_id, "expense", month_start, today.isoformat())
    exp_last_month = db.total_by_type(tg_id, "expense", last_month_start, last_month_end.isoformat())
    exp_this_week = db.total_by_type(tg_id, "expense", week_start, today.isoformat())
    inc_this_month = db.total_by_type(tg_id, "income", month_start, today.isoformat())
    cats = db.category_breakdown(tg_id, month_start, today.isoformat())

    lines = [
        f"📊 Foydalanuvchi statistikasi (bugun {today}):",
        f"- Shu oy xarajat: {exp_this_month:,.0f}",
        f"- O'tgan oy xarajat: {exp_last_month:,.0f}",
        f"- Shu hafta xarajat: {exp_this_week:,.0f}",
        f"- Shu oy daromad: {inc_this_month:,.0f}",
    ]
    if cats:
        lines.append("- Kategoriyalar:")
        for c, s in cats[:5]:
            lines.append(f"    • {c}: {s:,.0f}")
    return "\n".join(lines)


def analyze_month(tg_id: int) -> str:
    stats = _stats_text(tg_id)
    prompt = (
        "Sen aqlli o'zbek tilidagi moliyaviy murabbiysan. "
        "Quyidagi foydalanuvchi ma'lumotlariga asoslanib, qisqa (3-5 jumla) "
        "oylik moliyaviy tahlil va maslahat ber. O'zbek tilida, motivatsion bo'l:\n\n"
        f"{stats}"
    )
    ai = _gemini_call(prompt)
    if ai and not ai.startswith("[AI"):
        return "🤖 AI moliyaviy tahlil:\n\n" + ai
    # Fallback (aqlsiz)
    return _fallback_analysis(tg_id, stats)


def _fallback_analysis(tg_id: int, stats: str) -> str:
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    exp = db.total_by_type(tg_id, "expense", month_start, today.isoformat())
    inc = db.total_by_type(tg_id, "income", month_start, today.isoformat())
    cats = db.category_breakdown(tg_id, month_start, today.isoformat())
    msg = "📊 Oylik hisobot (aqliy tahlil):\n\n"
    msg += f"💸 Shu oy xarajatingiz: {exp:,.0f} so'm\n"
    msg += f"💰 Shu oy daromadingiz: {inc:,.0f} so'm\n"
    if inc > 0:
        balance = inc - exp
        msg += f"📈 Balans: {balance:,.0f} so'm\n"
    if cats:
        top = cats[0]
        msg += f"\n🔝 Eng katta xarajat: {top[0]} ({top[1]:,.0f} so'm)\n"
    msg += "\n💡 Maslahat: Har oy daromadingizning kamida 10% ini tejashga harakat qiling!"
    return msg


def daily_tip(tg_id: int) -> str:
    prompt = (
        "Sen o'zbek tilidagi moliyaviy murabbiysan. Foydalanuvchiga bugungi kunda "
        "bitta foydali va qisqa moliyaviy maslahat ber (1-2 jumla, o'zbekcha)."
    )
    ai = _gemini_call(prompt)
    if ai and not ai.startswith("[AI"):
        return "💡 Kunlik maslahat:\n" + ai
    tips = [
        "Kunlik xarajatlaringizni yozib boring — bu xarajatlarni nazorat qilishning birinchi qadami.",
        "Keraksiz obuna (subscription) laringizni tekshiring, ular jimgina pulingizni yeb qo'yadi.",
        "Maosh kelgan kuni darhol tejamkorlik uchun pul ajrating, qolganini sarflang.",
        "Katta xarid qilishdan oldin 24 soat kuting — impulsiv xarajatlar kamayadi.",
        "Oylik byudjet tuzing va undan chiqib ketmaslikka harakat qiling.",
    ]
    import random
    return "💡 Kunlik maslahat:\n" + random.choice(tips)


def smart_advice(tg_id: int) -> str:
    stats = _stats_text(tg_id)
    prompt = (
        "Sen o'zbek tilidagi moliyaviy murabbiysan. Foydalanuvchiga shaxsiy moliyaviy "
        "maslahat ber (3-4 jumla, aniq va amaliy). O'zbek tilida.\n\n" + stats
    )
    ai = _gemini_call(prompt)
    if ai and not ai.startswith("[AI"):
        return "🧠 Aqlli maslahat:\n\n" + ai
    return _fallback_analysis(tg_id, stats)


def predict_month_end(tg_id: int) -> str:
    today = date.today()
    month_start = today.replace(day=1)
    days_passed = (today - month_start).days + 1
    days_total = (today.replace(month=today.month % 12 + 1, day=1) - timedelta(days=1)).day
    if days_passed == 0:
        return "Hali oy boshlanmadi."
    exp = db.total_by_type(tg_id, "expense", month_start.isoformat(), today.isoformat())
    inc = db.total_by_type(tg_id, "income", month_start.isoformat(), today.isoformat())
    avg_daily = exp / days_passed
    pred_exp = avg_daily * days_total
    pred_balance = inc - pred_exp
    return (
        f"🔮 Oy oxiri bashorati:\n\n"
        f"📅 O'tgan kunlar: {days_passed}/{days_total}\n"
        f"💸 Kutilayotgan oylik xarajat: {pred_exp:,.0f} so'm\n"
        f"💰 Kutilayotgan balans (daromad − xarajat): {pred_balance:,.0f} so'm\n\n"
        f"💡 Kunlik o'rtacha xarajatingiz: {avg_daily:,.0f} so'm"
    )


def overspending_check(tg_id: int, daily_budget: float) -> str:
    if not daily_budget:
        return None
    today = date.today().isoformat()
    exp = db.total_by_type(tg_id, "expense", today, today)
    if exp > daily_budget:
        over = exp - daily_budget
        return (
            f"⚠️ Diqqat! Bugungi xarajatingiz kunlik byudjetdan oshib ketdi.\n"
            f"Byudjet: {daily_budget:,.0f} | Xarajat: {exp:,.0f} | Ortiqcha: {over:,.0f} so'm"
        )
    return None
