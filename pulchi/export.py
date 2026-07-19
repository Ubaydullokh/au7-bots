"""Ma'lumotlarni eksport qilish: CSV, Excel, PDF."""
import csv
from datetime import date
from pathlib import Path
from config import EXPORT_DIR
import db


def export_csv(tg_id: int) -> str:
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    rows = db.get_range(tg_id, month_start, today.isoformat())
    path = EXPORT_DIR / f"transactions_{tg_id}_{today.isoformat()}.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Sana", "Turi", "Miqdor", "Kategoriya", "Tavsif"])
        for r in rows:
            w.writerow([r["date"], r["type"], r["amount"], r["category"], r["description"]])
    return str(path)


def export_excel(tg_id: int) -> str:
    try:
        import openpyxl
    except ImportError:
        return None  # kutubxona o'rnatilmagan
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    rows = db.get_range(tg_id, month_start, today.isoformat())
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Xarajatlar"
    ws.append(["Sana", "Turi", "Miqdor", "Kategoriya", "Tavsif"])
    for r in rows:
        ws.append([r["date"], r["type"], r["amount"], r["category"], r["description"]])
    path = EXPORT_DIR / f"transactions_{tg_id}_{today.isoformat()}.xlsx"
    wb.save(str(path))
    return str(path)


def export_pdf(tg_id: int) -> str:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import mm
    except ImportError:
        return None
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    rows = db.get_range(tg_id, month_start, today.isoformat())
    path = EXPORT_DIR / f"report_{tg_id}_{today.isoformat()}.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4)
    styles = getSampleStyleSheet()
    data = [["Sana", "Turi", "Miqdor", "Kategoriya", "Tavsif"]]
    for r in rows:
        data.append([r["date"], r["type"], str(r["amount"]), r["category"], r["description"]])
    table = Table(data, colWidths=[25*mm, 20*mm, 25*mm, 25*mm, 50*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F8E9")]),
    ]))
    doc.build([Paragraph(f"Moliyaviy hisobot — {today.isoformat()}", styles["Title"]), table])
    return str(path)
