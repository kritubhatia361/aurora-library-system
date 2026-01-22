import sqlite3
from datetime import datetime, timedelta

class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect("aurora.db")
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            author TEXT,
            copies INTEGER,
            issued INTEGER,
            issue_date TEXT,
            return_date TEXT
        )
        """)
        self.conn.commit()

    def add_book(self, title, author, copies):
        self.cursor.execute("""
        INSERT INTO books (title, author, copies, issued)
        VALUES (?, ?, ?, 0)
        """, (title, author, copies))
        self.conn.commit()

    def get_books(self):
        self.cursor.execute("SELECT * FROM books")
        return self.cursor.fetchall()

    def issue_book(self, book_id, issue_date):
        return_date = (datetime.strptime(issue_date, "%Y-%m-%d") + timedelta(days=10)).strftime("%Y-%m-%d")

        self.cursor.execute("""
        UPDATE books
        SET issued = issued + 1,
            issue_date = ?,
            return_date = ?
        WHERE id = ? AND issued < copies
        """, (issue_date, return_date, book_id))
        self.conn.commit()

    def return_book(self, book_id):
        self.cursor.execute("""
        UPDATE books
        SET issued = issued - 1
        WHERE id = ? AND issued > 0
        """, (book_id,))
        self.conn.commit()
def delete_book(self, book_id):
    cursor = self.conn.cursor()
    cursor.execute("DELETE FROM books WHERE id=?", (book_id,))
    self.conn.commit()
