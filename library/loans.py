"""Rules and data for loans."""
from datetime import timedelta

BOOKS = {"atlas": 1, "cookbook": 2, "poems": 3, "robots": 2}     # book: number of copies
LOAN_DAYS = 14
FINE_FOR_A_DAY = 0.20
MAX_BOOKS = 3


class Refused(Exception):
    """A rule of the library says no. The text is for the member."""


def create_tables(db):
    db.execute("""CREATE TABLE IF NOT EXISTS loans (
        id INTEGER PRIMARY KEY, member TEXT, book TEXT, due TEXT, returned INTEGER DEFAULT 0)""")
    db.commit()


def open_loans(db, member):
    return db.execute("SELECT * FROM loans WHERE member = ? AND returned = 0", (member,)).fetchall()


def copies_left(db, book):
    out = db.execute("SELECT COUNT(*) FROM loans WHERE book = ? AND returned = 0", (book,)).fetchone()[0]
    return BOOKS[book] - out


def borrow(db, member, book, today):
    """Lend a book and give back the date when it is due."""
    if book not in BOOKS:
        raise Refused("We do not have this book.")
    if copies_left(db, book) == 0:
        raise Refused("All copies are out at the moment.")
    if len(open_loans(db, member)) >= MAX_BOOKS:
        raise Refused(f"You can have at most {MAX_BOOKS} books at a time.")
    due = today + timedelta(days=LOAN_DAYS)
    db.execute("INSERT INTO loans (member, book, due) VALUES (?, ?, ?)", (member, book, due.isoformat()))
    db.commit()
    return due




def fine(due, returned):
    """The day when the book is due is still free."""
    late = (returned - due).days
    return round(max(late, 0) * FINE_FOR_A_DAY, 2)
