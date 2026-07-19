"""Barcha botlarni bir vaqtda ishga tushiruvchi asosiy fayl (Koyeb uchun)."""
import asyncio
import importlib.util
import os
import sys
import threading

BASE = os.path.dirname(os.path.abspath(__file__))

# Botlar: (papka_nomi, main_module_nom, main_funksiya_nom)
BOTS = [
    ("pulchi", "main", "main"),
    ("lifeos", "main", "main"),
    ("au7reaksiya", "main", "main"),
    ("music", "main", "main"),
]


def load_bot(folder, module_name, func_name):
    """Bot papkasini yuklab, main() ni ALLAHIDA thread'da ishga tushiradi."""
    path = os.path.join(BASE, folder, f"{module_name}.py")
    cfg_path = os.path.join(BASE, folder, "config.py")

    # config ni yuklash (boshqa nom bilan, to'qnashmaslik uchun)
    cfg_spec = importlib.util.spec_from_file_location(f"cfg_{folder}", cfg_path)
    cfg_mod = importlib.util.module_from_spec(cfg_spec)
    sys.modules[f"cfg_{folder}"] = cfg_mod
    cfg_spec.loader.exec_module(cfg_mod)

    # asosiy modulni yuklash
    spec = importlib.util.spec_from_file_location(f"bot_{folder}", path)
    mod = importlib.util.module_from_spec(spec)
    # config import qilinganda shu papkani ishlatishi uchun
    sys.modules["config"] = cfg_mod
    sys.modules[f"bot_{folder}"] = mod
    # papkani PATH ga qo'shish (db, handlers import uchun)
    folder_path = os.path.join(BASE, folder)
    if folder_path not in sys.path:
        sys.path.insert(0, folder_path)
    # db ni shu papkaga redirect qilish (boshqa botlar bilan to'qnashmaslik)
    db_spec = importlib.util.spec_from_file_location(f"db_{folder}", os.path.join(folder_path, "db.py"))
    db_mod = importlib.util.module_from_spec(db_spec)
    sys.modules["db"] = db_mod
    sys.modules[f"db_{folder}"] = db_mod
    db_spec.loader.exec_module(db_mod)
    # handlers ni ham redirect qilish
    h_path = os.path.join(folder_path, "handlers.py")
    if os.path.exists(h_path):
        h_spec = importlib.util.spec_from_file_location(f"handlers_{folder}", h_path)
        h_mod = importlib.util.module_from_spec(h_spec)
        sys.modules["handlers"] = h_mod
        sys.modules[f"handlers_{folder}"] = h_mod
        h_spec.loader.exec_module(h_mod)
    spec.loader.exec_module(mod)

    fn = getattr(mod, func_name)
    t = threading.Thread(target=fn, daemon=True)
    t.start()
    print(f"✅ {folder} ishga tushdi (thread)")
    return t


def main_all():
    print("🚀 Barcha botlar ishga tushmoqda...")
    threads = []
    for folder, mod, fn in BOTS:
        try:
            t = load_bot(folder, mod, fn)
            threads.append(t)
        except Exception as e:
            print(f"❌ {folder} xato: {e}")
    print(f"✅ {len(threads)} ta bot ishga tushdi. Kutishda...")
    # Asosiy jarayon tugamasin
    try:
        while True:
            import time
            time.sleep(3600)
    except KeyboardInterrupt:
        print("⏹ To'xtatildi")


if __name__ == "__main__":
    main_all()
