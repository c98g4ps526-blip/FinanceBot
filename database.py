import sqlite3

DB_NAME = "finance.db"


def connect():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            shop TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def add_transaction(user_id, t_type, shop, category, amount):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (user_id, type, shop, category, amount)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, t_type, shop, category, amount))

    conn.commit()
    conn.close()


def get_balance(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM transactions
        WHERE type='income'
        AND user_id=?
    """, (user_id,))
    income = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM transactions
        WHERE type='expense'
        AND user_id=?
    """, (user_id,))
    expense = cursor.fetchone()[0]

    conn.close()

    return income, expense, income - expense


def get_last_transactions(user_id, limit=10):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT type, shop, category, amount, created_at
        FROM transactions
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT ?
    """, (user_id, limit))

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_statistics(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE type='expense'
        AND user_id=?
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, (user_id,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_today_statistics(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE type='expense'
        AND user_id=?
        AND date(created_at)=date('now','localtime')
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, (user_id,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_month_statistics(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE type='expense'
        AND user_id=?
        AND created_at >= datetime('now','-30 day')
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, (user_id,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def delete_last(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM transactions
        WHERE id = (
            SELECT id
            FROM transactions
            WHERE user_id=?
            ORDER BY id DESC
            LIMIT 1
        )
    """, (user_id,))

    conn.commit()
    conn.close()


init_db()