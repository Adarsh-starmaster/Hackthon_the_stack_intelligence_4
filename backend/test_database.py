import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.database import (
    add_case,
    get_accepted_findings,
    init_database,
    set_finding_decision,
)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_folder = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_folder.name) / "test.db"
        init_database(self.database_path)

    def tearDown(self):
        self.temp_folder.cleanup()

    def test_can_add_a_case(self):
        add_case(
            "CASE-SYNTH-001",
            "Alex Example",
            self.database_path,
        )

        connection = sqlite3.connect(self.database_path)
        row = connection.execute(
            "SELECT applicant_label FROM cases WHERE case_id = ?",
            ("CASE-SYNTH-001",),
        ).fetchone()
        connection.close()

        self.assertEqual(row[0], "Alex Example")

    def test_only_accepted_findings_are_returned(self):
        connection = sqlite3.connect(self.database_path)
        connection.execute(
            """
            INSERT INTO cases (case_id, applicant_label)
            VALUES (?, ?)
            """,
            ("CASE-SYNTH-002", "Morgan Fiction"),
        )
        connection.execute(
            """
            INSERT INTO findings (
                finding_id,
                case_id,
                field_name,
                finding_type,
                severity,
                explanation,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "FIND-SYNTH-001",
                "CASE-SYNTH-002",
                "date_of_birth",
                "material_conflict",
                "high",
                "The example dates do not match.",
                "pending",
            ),
        )
        connection.commit()
        connection.close()

        set_finding_decision(
            "CASE-SYNTH-002",
            "FIND-SYNTH-001",
            "rejected",
            "synthetic_reviewer",
            self.database_path,
        )

        accepted = get_accepted_findings(
            "CASE-SYNTH-002",
            self.database_path,
        )

        self.assertEqual(accepted, [])

    def test_invalid_decision_is_rejected(self):
        with self.assertRaises(ValueError):
            set_finding_decision(
                "CASE-SYNTH-002",
                "FIND-SYNTH-001",
                "maybe",
                "synthetic_reviewer",
                self.database_path,
            )


if __name__ == "__main__":
    unittest.main()