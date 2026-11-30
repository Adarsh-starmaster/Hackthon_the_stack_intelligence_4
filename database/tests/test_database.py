"""Schema rules and transaction behaviour."""

import sqlite3

import pytest

from database import repository
from database.connection import get_connection, init_database

FORM = {
    "full_name": "Alex Example", "date_of_birth": "1992-04-18",
    "address": "10 Example Street, Sampletown", "email": "a@example.com",
    "phone": "0000000", "account_type": "savings",
}


@pytest.fixture
def path(tmp_path):
    database = tmp_path / "test.db"
    init_database(database)
    repository.create_case(database, "CASE-1", FORM, "hash")
    return database


def test_initialising_twice_keeps_data(path):
    init_database(path)
    assert repository.load_case(path, "CASE-1")["case"]["full_name"] == "Alex Example"


def test_unknown_status_is_refused(path):
    connection = get_connection(path)
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("UPDATE cases SET status = 'approved'")
    connection.close()


def test_orphan_records_are_refused(path):
    with pytest.raises(sqlite3.IntegrityError):
        repository.save_document(path, "CASE-1", "DOC-1", "passport", "a.pdf", "a.pdf", 1)
    connection = get_connection(path)
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO audit_log (case_id, actor_label, action) VALUES ('NOPE','x','y')")
    connection.close()


def test_new_upload_keeps_the_earlier_version(path):
    for number in ("1", "2"):
        repository.save_document(path, "CASE-1", f"DOC-{number}", "identity_proof",
                                 "id.pdf", f"DOC-{number}.pdf", 10)
    data = repository.load_case(path, "CASE-1")
    assert [d["document_id"] for d in data["documents"]] == ["DOC-2"]
    assert len(data["document_history"]) == 2


def test_failed_change_is_rolled_back(path):
    with pytest.raises(RuntimeError):
        with repository.transaction(path) as db:
            db.execute("UPDATE cases SET status = 'complete'")
            raise RuntimeError("stop")
    assert repository.load_case(path, "CASE-1")["case"]["status"] == "submitted"


def test_completing_before_checks_is_refused(path):
    with pytest.raises(repository.Conflict):
        repository.complete_case(path, "CASE-1")
