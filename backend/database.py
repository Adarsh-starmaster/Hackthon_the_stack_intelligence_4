from pathlib import Path
import sqlite3


# Put the database file in backend/data/.
# This keeps it separate from your source code.
BACKEND_FOLDER = Path(__file__).resolve().parent
DATA_FOLDER = BACKEND_FOLDER / "data"
DATABASE_PATH = DATA_FOLDER / "onboarding.db"


def get_connection(database_path=DATABASE_PATH):
    """Open a database connection and enable foreign-key checks."""
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database(database_path=DATABASE_PATH):
    """Create the database tables if they do not already exist."""
    connection = get_connection(database_path)

    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS cases (
                case_id TEXT PRIMARY KEY,
                applicant_label TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'submitted'
                    CHECK (status IN (
                        'submitted',
                        'in_review',
                        'needs_information',
                        'complete'
                    )),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                case_id TEXT NOT NULL,
                document_type TEXT NOT NULL
                    CHECK (document_type IN (
                        'application_form',
                        'identity_proof',
                        'address_proof'
                    )),
                filename TEXT NOT NULL,
                is_synthetic INTEGER NOT NULL DEFAULT 1
                    CHECK (is_synthetic IN (0, 1)),
                processing_status TEXT NOT NULL DEFAULT 'received'
                    CHECK (processing_status IN (
                        'received',
                        'processed',
                        'failed'
                    )),
                FOREIGN KEY (case_id)
                    REFERENCES cases(case_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS field_observations (
                observation_id TEXT PRIMARY KEY,
                case_id TEXT NOT NULL,
                document_id TEXT,
                source_type TEXT NOT NULL
                    CHECK (source_type IN (
                        'application_form',
                        'document'
                    )),
                field_name TEXT NOT NULL,
                field_value TEXT NOT NULL,
                source_quote TEXT NOT NULL,
                page_number INTEGER,
                FOREIGN KEY (case_id)
                    REFERENCES cases(case_id)
                    ON DELETE CASCADE,
                FOREIGN KEY (document_id)
                    REFERENCES documents(document_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS findings (
                finding_id TEXT PRIMARY KEY,
                case_id TEXT NOT NULL,
                field_name TEXT NOT NULL,
                finding_type TEXT NOT NULL
                    CHECK (finding_type IN (
                        'missing_information',
                        'field_mismatch',
                        'likely_harmless_variation',
                        'material_conflict',
                        'expired_document',
                        'unreadable_information'
                    )),
                severity TEXT NOT NULL
                    CHECK (severity IN (
                        'info',
                        'low',
                        'medium',
                        'high'
                    )),
                explanation TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN (
                        'pending',
                        'accepted',
                        'rejected'
                    )),
                reviewer_label TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (case_id)
                    REFERENCES cases(case_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS finding_evidence (
                finding_id TEXT NOT NULL,
                observation_id TEXT NOT NULL,
                PRIMARY KEY (finding_id, observation_id),
                FOREIGN KEY (finding_id)
                    REFERENCES findings(finding_id)
                    ON DELETE CASCADE,
                FOREIGN KEY (observation_id)
                    REFERENCES field_observations(observation_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS requests (
                request_id TEXT PRIMARY KEY,
                case_id TEXT NOT NULL,
                request_text TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft'
                    CHECK (status IN (
                        'draft',
                        'approved',
                        'sent',
                        'cancelled'
                    )),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (case_id)
                    REFERENCES cases(case_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS audit_log (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id TEXT NOT NULL,
                actor_label TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (case_id)
                    REFERENCES cases(case_id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_documents_case_id
                ON documents(case_id);

            CREATE INDEX IF NOT EXISTS idx_findings_case_status
                ON findings(case_id, status);

            CREATE INDEX IF NOT EXISTS idx_observations_case_field
                ON field_observations(case_id, field_name);
            """
        )
        connection.commit()
    finally:
        connection.close()


def add_case(case_id, applicant_label, database_path=DATABASE_PATH):
    """Add one fictional applicant case to the database."""
    connection = get_connection(database_path)

    try:
        connection.execute(
            """
            INSERT INTO cases (case_id, applicant_label)
            VALUES (?, ?)
            """,
            (case_id, applicant_label),
        )
        connection.commit()
    finally:
        connection.close()


def set_finding_decision(
    case_id,
    finding_id,
    decision,
    reviewer_label,
    database_path=DATABASE_PATH,
):
    """Save a reviewer's decision and record it in the audit log."""
    if decision not in ("accepted", "rejected"):
        raise ValueError("Decision must be 'accepted' or 'rejected'.")

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            UPDATE findings
            SET status = ?, reviewer_label = ?
            WHERE case_id = ? AND finding_id = ?
            """,
            (decision, reviewer_label, case_id, finding_id),
        )

        if cursor.rowcount == 0:
            raise ValueError("Finding was not found for this case.")

        connection.execute(
            """
            INSERT INTO audit_log
                (case_id, actor_label, action, details)
            VALUES (?, ?, ?, ?)
            """,
            (
                case_id,
                reviewer_label,
                "finding_" + decision,
                finding_id,
            ),
        )

        connection.commit()
    finally:
        connection.close()


def get_accepted_findings(case_id, database_path=DATABASE_PATH):
    """Return findings the reviewer accepted for this case."""
    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            """
            SELECT finding_id, field_name, finding_type, severity, explanation
            FROM findings
            WHERE case_id = ? AND status = 'accepted'
            ORDER BY created_at
            """,
            (case_id,),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


if __name__ == "__main__":
    init_database()
    print(f"Database created at: {DATABASE_PATH}")
