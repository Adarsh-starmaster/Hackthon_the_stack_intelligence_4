"""All database queries. Multi-step changes run in one transaction."""

from contextlib import contextmanager

from database.connection import get_connection


class Conflict(Exception):
    """The case is not in a state that allows this action."""


class NotFound(Exception):
    pass


@contextmanager
def transaction(path):
    connection = get_connection(path)
    try:
        connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def _rows(connection, sql, values=()):
    return [dict(row) for row in connection.execute(sql, values)]


def _audit(connection, case_id, actor, action, details=""):
    connection.execute(
        "INSERT INTO audit_log (case_id, actor_label, action, details) VALUES (?, ?, ?, ?)",
        (case_id, actor, action, details),
    )


def _case(connection, case_id):
    row = connection.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
    if row is None:
        raise NotFound("Case not found.")
    return dict(row)


def _kyc(connection, case_id):
    row = connection.execute(
        "SELECT * FROM kyc_declarations WHERE case_id = ?", (case_id,)
    ).fetchone()
    return dict(row) if row else None


def _require(case, *statuses):
    if case["status"] not in statuses:
        raise Conflict(f"Not allowed while the case status is '{case['status']}'.")


def create_case(path, case_id, form, access_code_hash):
    with transaction(path) as db:
        db.execute(
            """INSERT INTO cases (case_id, applicant_label, full_name, date_of_birth,
                   address, email, phone, account_type, access_code_hash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (case_id, form["full_name"], form["full_name"], form["date_of_birth"],
             form["address"], form["email"], form["phone"], form["account_type"],
             access_code_hash),
        )
        _audit(db, case_id, "applicant", "case_created")


def load_case(path, case_id):
    """Everything about one case, limited to the latest check."""
    with transaction(path) as db:
        case = _case(db, case_id)
        current = (case_id, case["check_round"])
        history = _rows(
            db,
            "SELECT * FROM documents WHERE case_id = ? ORDER BY rowid DESC",
            (case_id,),
        )
        documents = sorted((d for d in history if d["is_current"]),
                           key=lambda d: d["document_type"], reverse=True)
        kyc = _kyc(db, case_id)
        findings = _rows(
            db,
            "SELECT * FROM findings WHERE case_id = ? AND check_round = ? ORDER BY rowid",
            current,
        )
        for finding in findings:
            finding["evidence"] = _rows(
                db,
                """SELECT o.* FROM finding_evidence fe
                   JOIN field_observations o ON o.observation_id = fe.observation_id
                   WHERE fe.finding_id = ? ORDER BY o.rowid""",
                (finding["finding_id"],),
            )
        fields = _rows(
            db,
            "SELECT * FROM field_observations WHERE case_id = ? AND check_round = ? ORDER BY rowid",
            current,
        )
        requests = _rows(
            db,
            "SELECT * FROM requests WHERE case_id = ? AND status != 'cancelled' ORDER BY rowid DESC",
            (case_id,),
        )
        audit = _rows(
            db,
            "SELECT * FROM audit_log WHERE case_id = ? ORDER BY audit_id",
            (case_id,),
        )
    return {
        "case": case,
        "documents": documents,
        "document_history": history,
        "kyc": kyc,
        "findings": findings,
        "fields": fields,
        "requests": requests,
        "audit": audit,
    }


def list_cases(path):
    with transaction(path) as db:
        return _rows(
            db,
            """SELECT c.case_id, c.applicant_label, c.status, c.created_at, c.check_round,
                   c.account_type, c.submitted_at,
                   (SELECT COUNT(*) FROM documents d WHERE d.case_id = c.case_id
                      AND d.is_current = 1) AS document_count,
                   (SELECT COUNT(*) FROM findings f WHERE f.case_id = c.case_id
                      AND f.check_round = c.check_round) AS finding_count,
                   (SELECT COUNT(*) FROM findings f WHERE f.case_id = c.case_id
                      AND f.check_round = c.check_round AND f.status = 'pending') AS pending_count
               FROM cases c
               ORDER BY COALESCE(c.submitted_at, c.created_at) DESC, c.rowid DESC""",
        )


def update_form(path, case_id, form):
    with transaction(path) as db:
        _require(_case(db, case_id), "submitted", "needs_information")
        db.execute(
            """UPDATE cases SET applicant_label = ?, full_name = ?, date_of_birth = ?,
                   address = ?, email = ?, phone = ?, account_type = ? WHERE case_id = ?""",
            (form["full_name"], form["full_name"], form["date_of_birth"],
             form["address"], form["email"], form["phone"], form["account_type"], case_id),
        )
        _audit(db, case_id, "applicant", "application_updated")


def save_kyc(path, case_id, kyc):
    columns = ("occupation", "annual_income", "source_of_funds", "politically_exposed",
               "foreign_tax_resident", "additional_details", "signature_name", "accepted")
    with transaction(path) as db:
        _require(_case(db, case_id), "submitted", "needs_information")
        db.execute(
            f"""INSERT OR REPLACE INTO kyc_declarations (case_id, {", ".join(columns)})
                VALUES (?, {", ".join("?" for _ in columns)})""",
            (case_id, *(kyc[c] for c in columns)),
        )
        _audit(db, case_id, "applicant", "kyc_declaration_saved")


def save_document(path, case_id, document_id, document_type, filename, stored_name, size):
    """Add a document, keeping any earlier version for the history."""
    with transaction(path) as db:
        _require(_case(db, case_id), "submitted", "needs_information")
        db.execute(
            "UPDATE documents SET is_current = 0 WHERE case_id = ? AND document_type = ?",
            (case_id, document_type),
        )
        db.execute(
            """INSERT INTO documents (document_id, case_id, document_type, filename,
                   stored_name, size_bytes)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (document_id, case_id, document_type, filename, stored_name, size),
        )
        _audit(db, case_id, "applicant", "document_uploaded", f"{document_type} {document_id}")


def save_check(path, case, kyc, document_ids, result):
    """Store the results of a check, unless the case changed while it was running."""
    case_id = case["case_id"]
    with transaction(path) as db:
        latest = _case(db, case_id)
        current_ids = {
            row["document_id"]
            for row in db.execute(
                "SELECT document_id FROM documents WHERE case_id = ? AND is_current = 1",
                (case_id,),
            )
        }
        unchanged = all(
            latest[key] == case[key]
            for key in ("status", "check_round", "full_name", "date_of_birth", "address")
        )
        changed = current_ids != set(document_ids) or _kyc(db, case_id) != kyc
        if not unchanged or changed:
            raise Conflict("The case changed while it was being checked. Try again.")

        check_round = latest["check_round"] + 1
        for o in result.observations:
            db.execute(
                """INSERT INTO field_observations (observation_id, case_id, document_id,
                       source_type, field_name, field_value, source_quote, page_number,
                       verified, check_round)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (o["observation_id"], case_id, o["document_id"], o["source_type"],
                 o["field_name"], o["field_value"], o["source_quote"], o["page_number"],
                 o["verified"], check_round),
            )
        for f in result.findings:
            db.execute(
                """INSERT INTO findings (finding_id, case_id, field_name, finding_type,
                       severity, explanation, rule_id, source, applicant_text, check_round)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f["finding_id"], case_id, f["field_name"], f["finding_type"],
                 f["severity"], f["explanation"], f["rule_id"], f["source"],
                 f["applicant_text"], check_round),
            )
            for observation_id in f["evidence"]:
                db.execute(
                    "INSERT INTO finding_evidence (finding_id, observation_id) VALUES (?, ?)",
                    (f["finding_id"], observation_id),
                )
        for document_id, (status, mode) in result.extraction.items():
            db.execute(
                "UPDATE documents SET processing_status = ?, extraction_mode = ? WHERE document_id = ?",
                (status, mode, document_id),
            )
        db.execute(
            """UPDATE cases SET status = 'in_review', check_round = ?,
                   submitted_at = CURRENT_TIMESTAMP WHERE case_id = ?""",
            (check_round, case_id),
        )
        db.execute(
            "UPDATE requests SET status = 'cancelled' WHERE case_id = ? AND status = 'draft'",
            (case_id,),
        )
        _audit(db, case_id, "system", "checks_completed",
               f"round {check_round}, {len(result.findings)} findings, AI mode {result.ai.mode}")


def decide(path, finding_id, decision, note):
    with transaction(path) as db:
        row = db.execute("SELECT * FROM findings WHERE finding_id = ?", (finding_id,)).fetchone()
        if row is None:
            raise NotFound("Finding not found.")
        case = _case(db, row["case_id"])
        _require(case, "in_review")
        if row["check_round"] != case["check_round"]:
            raise Conflict("This finding belongs to an earlier check.")
        db.execute(
            """UPDATE findings SET status = ?, reviewer_label = 'reviewer', reviewer_note = ?
               WHERE finding_id = ?""",
            (decision, note, finding_id),
        )
        # Any draft is now out of date.
        db.execute(
            "UPDATE requests SET status = 'cancelled' WHERE case_id = ? AND status = 'draft'",
            (case["case_id"],),
        )
        _audit(db, case["case_id"], "reviewer", f"finding_{decision}", finding_id)
        return case["case_id"]


def reviewed_findings(db, case):
    """Accepted findings of the latest check. All findings must be decided first."""
    findings = _rows(
        db,
        "SELECT * FROM findings WHERE case_id = ? AND check_round = ? ORDER BY rowid",
        (case["case_id"], case["check_round"]),
    )
    pending = sum(f["status"] == "pending" for f in findings)
    if pending:
        raise Conflict(f"{pending} finding(s) still need a decision.")
    return [f for f in findings if f["status"] == "accepted"]


def accepted_for_draft(path, case_id):
    with transaction(path) as db:
        case = _case(db, case_id)
        _require(case, "in_review")
        accepted = reviewed_findings(db, case)
        if not accepted:
            raise Conflict("No findings were accepted, so there is nothing to request.")
        return case, accepted


def save_draft(path, case_id, request_id, text, drafted_by, finding_ids):
    with transaction(path) as db:
        case = _case(db, case_id)
        _require(case, "in_review")
        if [f["finding_id"] for f in reviewed_findings(db, case)] != finding_ids:
            raise Conflict("Decisions changed while drafting. Draft again.")
        db.execute(
            "UPDATE requests SET status = 'cancelled' WHERE case_id = ? AND status = 'draft'",
            (case_id,),
        )
        db.execute(
            """INSERT INTO requests (request_id, case_id, request_text, drafted_by)
               VALUES (?, ?, ?, ?)""",
            (request_id, case_id, text, drafted_by),
        )
        _audit(db, case_id, "system", "request_drafted", f"{request_id} by {drafted_by}")


def send_request(path, case_id, request_id, text):
    with transaction(path) as db:
        _require(_case(db, case_id), "in_review")
        row = db.execute(
            "SELECT * FROM requests WHERE request_id = ? AND case_id = ? AND status = 'draft'",
            (request_id, case_id),
        ).fetchone()
        if row is None:
            raise Conflict("This draft is out of date. Draft the request again.")
        edited = text != row["request_text"]
        db.execute(
            """UPDATE requests SET request_text = ?, status = 'sent', sent_at = CURRENT_TIMESTAMP
               WHERE request_id = ?""",
            (text, request_id),
        )
        db.execute("UPDATE cases SET status = 'needs_information' WHERE case_id = ?", (case_id,))
        _audit(db, case_id, "reviewer", "request_sent",
               f"{request_id}{' edited by reviewer' if edited else ''}")


def get_document(path, document_id):
    with transaction(path) as db:
        row = db.execute(
            "SELECT * FROM documents WHERE document_id = ?", (document_id,)
        ).fetchone()
    if row is None:
        raise NotFound("Document not found.")
    return dict(row)


def complete_case(path, case_id):
    """A human closes a case that needs no further information."""
    with transaction(path) as db:
        case = _case(db, case_id)
        _require(case, "in_review")
        if reviewed_findings(db, case):
            raise Conflict("Accepted findings must be sent to the applicant first.")
        db.execute("UPDATE cases SET status = 'complete' WHERE case_id = ?", (case_id,))
        _audit(db, case_id, "reviewer", "case_completed")
