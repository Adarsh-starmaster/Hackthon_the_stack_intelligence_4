from backend.database import (
    init_database,
    add_case,
    get_connection,
)


def seed():
    init_database()

    cases = [
        ("CASE-SYNTH-001", "Alex Example"),
        ("CASE-SYNTH-002", "Morgan Fiction"),
        ("CASE-SYNTH-003", "Riley Fiction"),
    ]

    connection = get_connection()
    try:
        for case_id, applicant_label in cases:
            connection.execute(
                """
                INSERT OR IGNORE INTO cases
                    (case_id, applicant_label, status)
                VALUES (?, ?, 'submitted')
                """,
                (case_id, applicant_label),
            )
        connection.commit()
    finally:
        connection.close()

    print("Seeded 3 synthetic cases")


if __name__ == "__main__":
    seed()