"""Ma'lumotlar bazasi (SQLite)."""
import sqlite3
from datetime import datetime, date
from pathlib import Path
from config import DB_PATH, CURRENCIES, CATEGORIES

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    telegram_id INTEGER PRIMARY KEY,
    fullname TEXT,
    currency TEXT DEFAULT 'UZS',
    timezone TEXT DEFAULT '+5',
    monthly_budget REAL,
    weekly_budget REAL,
    daily_budget REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,            -- 'expense' | 'income'
    amount REAL NOT NULL,
    category TEXT,
    description TEXT,
    date TEXT NOT NULL,            -- YYYY-MM-DD
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(telegram_id)
);
CREATE TABLE IF NOT EXISTS saving_goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    goal_name TEXT,
    target_amount REAL,
    current_amount REAL DEFAULT 0,
    deadline TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(telegram_id)
);
CREATE TABLE IF NOT EXISTS user_badges (
    user_id INTEGER,
    badge TEXT,
    earned_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, badge)
);
"""

_conn = None


def get_conn():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn.executescript(_SCHEMA)
    return _conn


def ensure_user(tg_id: int, fullname: str = None):
    c = get_conn()
    c.execute("INSERT OR IGNORE INTO users (telegram_id, fullname) VALUES (?, ?)", (tg_id, fullname))
    if fullname:
        c.execute("UPDATE users SET fullname=? WHERE telegram_id=?", (fullname, tg_id))
    c.commit()


def get_user(tg_id: int):
    c = get_conn()
    row = c.execute("SELECT * FROM users WHERE telegram_id=?", (tg_id,)).fetchone()
    return dict(row) if row else None


def update_user(tg_id: int, **fields):
    c = get_conn()
    if not fields:
        return
    sets = ", ".join(f"{k}=?" for k in fields)
    vals = list(fields.values()) + [tg_id]
    c.execute(f"UPDATE users SET {sets} WHERE telegram_id=?", vals)
    c.commit()


def add_transaction(tg_id: int, t_type: str, amount: float, category: str, description: str, d: str = None):
    c = get_conn()
    if d is None:
        d = date.today().isoformat()
    c.execute(
        "INSERT INTO transactions (user_id, type, amount, category, description, date) VALUES (?,?,?,?,?,?)",
        (tg_id, t_type, amount, category, description, d),
    )
    c.commit()
    return c.lastrowid


def get_transactions(tg_id: int, t_type: str = None, d: str = None):
    c = get_conn()
    q = "SELECT * FROM transactions WHERE user_id=?"
    args = [tg_id]
    if t_type:
        q += " AND type=?"
        args.append(t_type)
    if d:
        q += " AND date=?"
        args.append(d)
    q += " ORDER BY date DESC, id DESC"
    rows = c.execute(q, args).fetchall()
    return [dict(r) for r in rows]


def get_range(tg_id: int, start: str, end: str, t_type: str = None):
    c = get_conn()
    q = "SELECT * FROM transactions WHERE user_id=? AND date>=? AND date<=?"
    args = [tg_id, start, end]
    if t_type:
        q += " AND type=?"
        args.append(t_type)
    q += " ORDER BY date DESC"
    rows = c.execute(q, args).fetchall()
    return [dict(r) for r in rows]


def add_goal(tg_id: int, name: str, target: float, deadline: str = None):
    c = get_conn()
    c.execute(
        "INSERT INTO saving_goals (user_id, goal_name, target_amount, deadline) VALUES (?,?,?,?)",
        (tg_id, name, target, deadline),
    )
    c.commit()
    return c.lastrowid


def get_goals(tg_id: int):
    c = get_conn()
    rows = c.execute("SELECT * FROM saving_goals WHERE user_id=? ORDER BY id DESC", (tg_id,)).fetchall()
    return [dict(r) for r in rows]


def update_goal(goal_id: int, **fields):
    c = get_conn()
    sets = ", ".join(f"{k}=?" for k in fields)
    c.execute(f"UPDATE saving_goals SET {sets} WHERE id=?", list(fields.values()) + [goal_id])
    c.commit()


def award_badge(tg_id: int, badge: str):
    c = get_conn()
    c.execute("INSERT OR IGNORE INTO user_badges (user_id, badge) VALUES (?,?)", (tg_id, badge))
    c.commit()


def get_badges(tg_id: int):
    c = get_conn()
    rows = c.execute("SELECT badge FROM user_badges WHERE user_id=?", (tg_id,)).fetchall()
    return [r["badge"] for r in rows]


def total_by_type(tg_id: int, t_type: str, start: str, end: str):
    c = get_conn()
    row = c.execute(
        "SELECT COALESCE(SUM(amount),0) AS s FROM transactions WHERE user_id=? AND type=? AND date>=? AND date<=?",
        (tg_id, t_type, start, end),
    ).fetchone()
    return row["s"] if row else 0.0


def category_breakdown(tg_id: int, start: str, end: str):
    c = get_conn()
    rows = c.execute(
        "SELECT category, SUM(amount) AS s FROM transactions WHERE user_id=? AND type='expense' AND date>=? AND date<=? GROUP BY category ORDER BY s DESC",
        (tg_id, start, end),
    ).fetchall()
    return [(r["category"], r["s"]) for r in rows]


def clear_user_data(tg_id: int):
    """Foydalanuvchi ma'lumotlarini to'liq tozalash (noldan boshlash).
    Currency/fullname saqlanib qoladi, lekin barcha yozuvlar o'chiriladi."""
    c = get_conn()
    c.execute("DELETE FROM transactions WHERE user_id=?", (tg_id,))
    c.execute("DELETE FROM saving_goals WHERE user_id=?", (tg_id,))
    c.execute("DELETE FROM user_badges WHERE user_id=?", (tg_id,))
    c.execute(
        "UPDATE users SET monthly_budget=NULL, weekly_budget=NULL, daily_budget=NULL WHERE telegram_id=?",
        (tg_id,),
    )
    c.commit()


def distinct_users():
    c = get_conn()
    rows = c.execute("SELECT telegram_id FROM users").fetchall()
    return [r["telegram_id"] for r in rows]
