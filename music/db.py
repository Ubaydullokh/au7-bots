"""AU7 Music - ma'lumotlar bazasi."""
import sqlite3

DB = "music.db"


def init():
    conn = sqlite3.connect(DB, check_same_thread=False)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            fullname TEXT,
            lang TEXT DEFAULT 'uz',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    # Qidiruv tarixi (qaytish sababi #3)
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            query TEXT,
            title TEXT,
            url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    # Sevimlilar (qaytish sababi #2)
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    # Kunlik qidiruv statistikasi (kunlik top-10 uchun)
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS search_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            count INTEGER DEFAULT 1,
            date DATE DEFAULT CURRENT_DATE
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
        "INSERT OR IGNORE INTO users (telegram_id, fullname, lang) VALUES (?, ?, ?)",
        (tid, fullname, lang),
    )
    conn.commit()
    conn.close()


def add_history(user_id, query, title, url):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO history (user_id, query, title, url) VALUES (?, ?, ?, ?)",
        (user_id, query, title, url),
    )
    conn.commit()
    conn.close()


def add_favorite(user_id, title, url):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO favorites (user_id, title, url) VALUES (?, ?, ?)",
        (user_id, title, url),
    )
    conn.commit()
    conn.close()


def get_favorites(user_id, limit=20):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, title, url FROM favorites WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def get_history(user_id, limit=20):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT DISTINCT title, url FROM history WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def is_favorite(user_id, url):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT 1 FROM favorites WHERE user_id=? AND url=?", (user_id, url))
    row = c.fetchone()
    conn.close()
    return row is not None


def add_search_stat(query):
    conn = get_conn()
    c = conn.cursor()
    # Bugungi kun uchun mavjudmi?
    c.execute(
        "SELECT id, count FROM search_stats WHERE query=? AND date=CURRENT_DATE",
        (query,),
    )
    row = c.fetchone()
    if row:
        c.execute("UPDATE search_stats SET count=? WHERE id=?", (row[1] + 1, row[0]))
    else:
        c.execute("INSERT INTO search_stats (query) VALUES (?)", (query,))
    conn.commit()
    conn.close()


def get_daily_top(limit=10):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT query, SUM(count) as total FROM search_stats "
        "WHERE date >= DATE('now', '-1 day') "
        "GROUP BY query ORDER BY total DESC LIMIT ?",
        (limit,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def get_user_suggestions(user_id, limit=5):
    """Foydalanuvchining tarixidan tavsiya (boshqa odamlar ham shuni izlagan."""
    conn = get_conn()
    c = conn.cursor()
    # Foydalanuvchi qidirgan so'zlarga o'xshash boshqalar qidirganlar
    c.execute(
        "SELECT DISTINCT h2.query FROM history h1 "
        "JOIN history h2 ON h1.query = h2.query "
        "WHERE h1.user_id=? AND h2.user_id != ? "
        "ORDER BY h2.id DESC LIMIT ?",
        (user_id, user_id, limit),
    )
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]
