import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.database import (
    add_case,
    add_document,
    add_finding,
    add_field_observation,
    get_accepted_findings,
    get_case,
    get_case_findings,
    get_finding_evidence,
    init_database,
    link_finding_to_evidence,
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

    def test_rejected_finding_is_not_returned_as_accepted(self):
        add_case(
            "CASE-SYNTH-002",
            "Morgan Fiction",
            self.database_path,
        )

        connection = sqlite3.connect(self.database_path)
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
                "address",
                "likely_harmless_variation",
                "low",
                "The example address formatting differs.",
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
                "CASE-SYNTH-999",
                "FIND-SYNTH-999",
                "maybe",
                "synthetic_reviewer",
                self.database_path,
            )
    def test_finding_has_evidence(self):
        add_case(
            "CASE-SYNTH-100",
            "Test Applicant",
            self.database_path,
        )

        add_finding(
            "CASE-SYNTH-100",
            "FIND-SYNTH-100",
            "date_of_birth",
            "material_conflict",
            "high",
            "The application and identity document dates differ.",
            self.database_path,
        )

        add_field_observation(
            "OBS-SYNTH-100",
            "CASE-SYNTH-100",
            "application_form",
            "date_of_birth",
            "1988-03-14",
            "1988-03-14",
            None,
            None,
            self.database_path,
        )

        link_finding_to_evidence(
            "FIND-SYNTH-100",
            "OBS-SYNTH-100",
            self.database_path,
        )

        evidence = get_finding_evidence(
            "FIND-SYNTH-100",
            self.database_path,
        )

        self.assertEqual(len(evidence), 1)
        self.assertEqual(evidence[0]["field_value"], "1988-03-14")

    def test_material_conflict_keeps_source_evidence(self):
        add_case(
            "CASE-SYNTH-100",
            "Test Applicant",
            self.database_path,
        )

        add_document(
            "CASE-SYNTH-100",
            "DOC-SYNTH-100",
            "identity_proof",
            "synthetic_identity.txt",
            True,
            self.database_path,
        )

        add_field_observation(
            "OBS-APP-DOB",
            "CASE-SYNTH-100",
            "application_form",
            "date_of_birth",
            "1988-03-14",
            "1988-03-14",
            None,
            None,
            self.database_path,
        )

        add_field_observation(
            "OBS-DOC-DOB",
            "CASE-SYNTH-100",
            "document",
            "date_of_birth",
            "1988-03-19",
            "Date of birth: 1988-03-19",
            "DOC-SYNTH-100",
            1,
            self.database_path,
        )

        add_finding(
            "CASE-SYNTH-100",
            "FIND-SYNTH-100",
            "date_of_birth",
            "material_conflict",
            "high",
            "The application and identity document dates differ.",
            self.database_path,
        )

        link_finding_to_evidence(
            "FIND-SYNTH-100",
            "OBS-APP-DOB",
            self.database_path,
        )

        link_finding_to_evidence(
            "FIND-SYNTH-100",
            "OBS-DOC-DOB",
            self.database_path,
        )

        evidence = get_finding_evidence(
            "FIND-SYNTH-100",
            self.database_path,
        )

        self.assertEqual(len(evidence), 2)
        self.assertEqual(
            set(item["source_type"] for item in evidence),
            {"application_form", "document"},
        )

        set_finding_decision(
            "CASE-SYNTH-100",
            "FIND-SYNTH-100",
            "accepted",
            "synthetic_reviewer",
            self.database_path,
        )

        findings = get_case_findings(
            "CASE-SYNTH-100",
            self.database_path,
        )

        self.assertEqual(findings[0]["status"], "accepted")



if __name__ == "__main__":
    unittest.main()

