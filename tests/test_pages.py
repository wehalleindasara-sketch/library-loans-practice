import pytest

from library import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(str(tmp_path / "test.db")).test_client()


def test_home_shows_how_many_copies_are_left(client):
    assert "1 of 1 left" in client.get("/").text


def test_a_book_without_copies_cannot_be_chosen(client):
    client.post("/borrow", data={"member": "nila", "book": "atlas"})
    page = client.get("/").text
    assert "All copies are out" in page
    assert page.count("disabled") == 1


def test_a_refused_loan_explains_why(client):
    client.post("/borrow", data={"member": "nila", "book": "atlas"})
    reply = client.post("/borrow", data={"member": "omar", "book": "atlas"})
    assert reply.status_code == 409
    assert "All copies are out at the moment." in reply.text


def test_a_name_is_shown_as_text_and_not_as_html(client):
    reply = client.post("/borrow", data={"member": "<b>x</b>", "book": "poems"})
    assert "<b>x</b>" not in reply.text
