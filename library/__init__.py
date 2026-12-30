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

    with app.app_context():
        loans.create_tables(db())

    @app.get("/")
    def home():
        return render_template("home.html", books=loans.BOOKS, version=VERSION)

    @app.post("/borrow")
    def borrow():
        try:
            due = loans.borrow(db(), request.form["member"], request.form["book"], date.today())
        except loans.Refused as reason:
            return render_template("message.html", text=str(reason)), 409
        return render_template("message.html", text=f"Please bring it back by {due}.")

    @app.get("/member/<member>")
    def member_loans(member):
        return {"member": member, "books": [row["book"] for row in loans.open_loans(db(), member)]}

    @app.get("/health")
    def health():
        return {"status": "ok", "version": VERSION}

    return app
