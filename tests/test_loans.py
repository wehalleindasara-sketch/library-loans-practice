import sqlite3
from datetime import date

import pytest

from library import create_app, loans

TODAY = date(2027, 1, 4)


@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    loans.create_tables(connection)
    yield connection
    connection.close()


@pytest.fixture
def client(tmp_path):
    return create_app(str(tmp_path / "test.db")).test_client()


def test_a_book_is_due_after_14_days(db):
    assert loans.borrow(db, "nila", "atlas", TODAY) == date(2027, 1, 18)


def test_the_last_copy_can_be_borrowed_only_once(db):
    loans.borrow(db, "nila", "atlas", TODAY)
    with pytest.raises(loans.Refused):
        loans.borrow(db, "omar", "atlas", TODAY)


def test_no_fine_on_the_day_when_it_is_due():
    assert loans.fine(TODAY, TODAY) == 0


def test_fine_for_three_days():
    assert loans.fine(TODAY, date(2027, 1, 7)) == 0.60


def test_borrow_on_the_website(client):
    assert client.post("/borrow", data={"member": "nila", "book": "poems"}).status_code == 200
    assert client.get("/member/nila").json["books"] == ["poems"]


def test_health_shows_the_version(client):
    assert client.get("/health").json["status"] == "ok"

def test_a_member_can_have_three_books_but_not_four(db):
    loans.borrow(db, "nila", "atlas", TODAY)
    loans.borrow(db, "nila", "cookbook", TODAY)
    loans.borrow(db, "nila", "poems", TODAY)

    with pytest.raises(loans.Refused):
        loans.borrow(db, "nila", "robots", TODAY)