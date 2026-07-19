"""LifeOS AI - ma'lumotlar bazasi."""
import sqlite3

DB = "lifeos.db"


def init():
    conn = sqlite3.connect(DB, check_same_thread=False)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            fullname TEXT,
            language TEXT DEFAULT 'uz',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            module TEXT,
            request TEXT,
            response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    # Pulchi uchun alohida jadval
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT,
            amount REAL,
            category TEXT,
            note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    # Reja / eslatmalar
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            text TEXT,
            done INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def get_conn():
    return sqlite3.connect(DB, check_same_thread=False)


def add_user(tid, fullname, lang="uz"):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT OR IGNORE INTO users (telegram_id, fullname, language) VALUES (?, ?, ?)",
        (tid, fullname, lang),
    )
    conn.commit()
    conn.close()


def get_user(tid):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT telegram_id, fullname, language FROM users WHERE telegram_id=?", (tid,))
    row = c.fetchone()
    conn.close()
    return row


def set_lang(tid, lang):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE users SET language=? WHERE telegram_id=?", (lang, tid))
    conn.commit()
    conn.close()


def add_history(user_id, module, request, response):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO history (user_id, module, request, response) VALUES (?, ?, ?, ?)",
        (user_id, module, request, response),
    )
    conn.commit()
    conn.close()


def add_transaction(user_id, ttype, amount, category, note=""):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO transactions (user_id, type, amount, category, note) VALUES (?, ?, ?, ?, ?)",
        (user_id, ttype, amount, category, note),
    )
    conn.commit()
    conn.close()


def get_transactions(user_id, limit=50):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT type, amount, category, note, created_at FROM transactions "
        "WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def totals(user_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE user_id=? AND type='income'", (user_id,))
    income = c.fetchone()[0]
    c.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE user_id=? AND type='expense'", (user_id,))
    expense = c.fetchone()[0]
    conn.close()
    return income, expense


def add_todo(user_id, text):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO todos (user_id, text) VALUES (?, ?)", (user_id, text))
    conn.commit()
    conn.close()


def get_todos(user_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, text, done FROM todos WHERE user_id=? ORDER BY id DESC", (user_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def toggle_todo(tid):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE todos SET done = 1 - done WHERE id=?", (tid,))
    conn.commit()
    conn.close()
