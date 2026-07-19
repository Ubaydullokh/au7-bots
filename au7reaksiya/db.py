"""Kanal kuzatuvchi bot - ma'lumotlar bazasi."""
import sqlite3

DB = "reactions.db"


def init():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS reactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            full_name TEXT,
            chat_id INTEGER,
            message_id INTEGER,
            emoji TEXT,
            action TEXT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def add_reaction(user_id, username, full_name, chat_id, message_id, emoji, action):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO reactions (user_id, username, full_name, chat_id, message_id, emoji, action) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, username, full_name, chat_id, message_id, emoji, action),
    )
    conn.commit()
    conn.close()


def all_reactions(limit=300):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT user_id, username, full_name, message_id, emoji, action, date "
        "FROM reactions ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def top_emojis(limit=10):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT emoji, COUNT(*) as n FROM reactions WHERE action='add' GROUP BY emoji "
        "ORDER BY n DESC LIMIT ?",
        (limit,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def top_users(limit=10):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT full_name, username, COUNT(*) as n FROM reactions WHERE action='add' "
        "GROUP BY user_id ORDER BY n DESC LIMIT ?",
        (limit,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def total_reactions():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM reactions WHERE action='add'")
    n = c.fetchone()[0]
    conn.close()
    return n
