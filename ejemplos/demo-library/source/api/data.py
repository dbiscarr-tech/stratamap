"""Database access."""
import os

import psycopg

DATABASE_URL = os.environ["DATABASE_URL"]


def _run(sql, *params):
    with psycopg.connect(DATABASE_URL) as db:
        cursor = db.execute(sql, params)
        return cursor.fetchall() if cursor.description else []


def find_books(text):
    return _run("SELECT id, title FROM book WHERE title ILIKE %s", f"%{text}%")


def create_loan(reader_id, book_id):
    return _run("INSERT INTO loan (reader_id, book_id, due_on) VALUES (%s, %s, CURRENT_DATE + 14) RETURNING id", reader_id, book_id)


def close_loan(loan_id):
    _run("UPDATE loan SET returned_on = CURRENT_DATE WHERE id = %s", loan_id)


def loans_due_soon():
    return _run("SELECT reader.email, book.title FROM loan JOIN reader ON reader.id = loan.reader_id "
                "JOIN book ON book.id = loan.book_id WHERE returned_on IS NULL AND due_on = CURRENT_DATE + 2")
