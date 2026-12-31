"""A small library: borrow a book, bring it back, see what is late."""
import os
import sqlite3
from datetime import date

from flask import Flask, g, render_template, request

from . import loans

VERSION = "1.0"


def create_app(database=None):
    app = Flask(__name__)
    app.config["DATABASE"] = database or os.environ.get("DATABASE", "library.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close(error):
        if "db" in g:
            g.pop("db").close()

    @app.context_processor
    def version():
        return {"version": VERSION}

    with app.app_context():
        loans.create_tables(db())

    @app.get("/")
    def home():
        books = [{"name": book, "copies": copies, "left": loans.copies_left(db(), book)}
                 for book, copies in loans.BOOKS.items()]
        return render_template("home.html", books=books, days=loans.LOAN_DAYS, fine=loans.FINE_FOR_A_DAY)

    @app.post("/borrow")
    def borrow():
        try:
            due = loans.borrow(db(), request.form["member"], request.form["book"], date.today())
        except loans.Refused as reason:
            return render_template("message.html", ok=False, title="Sorry, not this time", text=str(reason)), 409
        return render_template("message.html", ok=True, title="Enjoy your book",
                               text=f"Please bring it back by {due:%d %B %Y}.")

    @app.get("/member/<member>")
    def member_loans(member):
        return {"member": member, "books": [row["book"] for row in loans.open_loans(db(), member)]}

    @app.get("/health")
    def health():
        return {"status": "ok", "version": VERSION}

    return app
