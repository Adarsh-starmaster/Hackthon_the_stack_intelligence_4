"""The API journey, access checks and invalid input."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from sample_data.cases import build_cases, make_pdf

CASES = {c["slug"]: c for c in build_cases()}
REVIEWER = {"X-Reviewer-Token": "test-token"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_MODE", "mock")
    monkeypatch.setenv("REVIEWER_TOKEN", "test-token")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "api.db"))
    monkeypatch.setenv("UPLOAD_FOLDER", str(tmp_path / "uploads"))
    with TestClient(create_app()) as test_client:
        yield test_client


def create(client, case):
    response = client.post("/api/cases", json=case["application"])
    assert response.status_code == 201, response.text
    body = response.json()
    return body["case_id"], {"X-Access-Code": body["access_code"]}


def upload(client, case_id, headers, document_type, content, name="file.pdf"):
    return client.post(
        f"/api/cases/{case_id}/documents",
        headers=headers,
        data={"document_type": document_type},
        files={"file": (name, content, "application/pdf")},
    )


def declare(client, case_id, headers, kyc):
    return client.put(f"/api/cases/{case_id}/kyc", headers=headers, json=kyc)


def submit(client, slug):
    case = CASES[slug]
    case_id, headers = create(client, case)
    if case["kyc"] is not None:
        assert declare(client, case_id, headers, case["kyc"]).status_code == 200
    for kind in ("identity_proof", "address_proof"):
        if case[kind] is not None:
            assert upload(client, case_id, headers, kind, make_pdf(case[kind])).status_code == 201
    response = client.post(f"/api/cases/{case_id}/check", headers=headers)
    assert response.status_code == 200, response.text
    return case_id, headers


def review(client, case_id):
    return client.get(f"/api/review/cases/{case_id}", headers=REVIEWER).json()


def decide(client, finding, decision="accepted"):
    return client.patch(f"/api/review/findings/{finding['finding_id']}",
                        headers=REVIEWER, json={"decision": decision})


def test_full_correction_loop(client):
    case_id, headers = submit(client, "12-several-problems")
    base = f"/api/review/cases/{case_id}"
    findings = review(client, case_id)["findings"]
    assert len(findings) == 4  # three problems and one harmless variation

    # Nothing can be drafted until every finding has a decision.
    assert client.post(f"{base}/draft", headers=REVIEWER).status_code == 409
    for finding in findings:
        harmless = finding["finding_type"] == "likely_harmless_variation"
        assert decide(client, finding, "rejected" if harmless else "accepted").status_code == 200

    # The applicant cannot see findings or the draft.
    drafted = client.post(f"{base}/draft", headers=REVIEWER).json()
    hidden = client.get(f"/api/cases/{case_id}", headers=headers).json()
    assert "findings" not in hidden and hidden["request_message"] is None

    request = drafted["request"]
    assert "4." not in request["request_text"] and "3." in request["request_text"]
    assert "Lake Rd" not in request["request_text"]
    sent = client.post(f"{base}/send", headers=REVIEWER, json={
        "request_id": request["request_id"], "request_text": request["request_text"]})
    assert sent.status_code == 200, sent.text
    seen = client.get(f"/api/cases/{case_id}", headers=headers).json()
    assert seen["status"] == "needs_information"
    assert seen["request_message"] == request["request_text"]

    # Resubmit corrected documents and check again.
    recent_bill = CASES["04-expired-identity"]["address_proof"]  # valid, for Sam
    valid_identity = CASES["06-harmless-address"]["identity_proof"]
    upload(client, case_id, headers, "identity_proof", make_pdf(valid_identity))
    upload(client, case_id, headers, "address_proof", make_pdf(recent_bill))
    assert client.post(f"/api/cases/{case_id}/check", headers=headers).status_code == 200
    again = review(client, case_id)
    assert again["check_round"] == 2 and again["findings"] == []
    assert len(again["previous_requests"]) == 1

    done = client.post(f"{base}/complete", headers=REVIEWER)
    assert done.json()["status"] == "complete"
    actions = [event["action"] for event in done.json()["audit"]]
    assert "request_sent" in actions and "case_completed" in actions


def test_changing_a_decision_cancels_the_draft(client):
    case_id, _ = submit(client, "03-date-of-birth-conflict")
    finding = review(client, case_id)["findings"][0]
    decide(client, finding)
    base = f"/api/review/cases/{case_id}"
    request = client.post(f"{base}/draft", headers=REVIEWER).json()["request"]
    decide(client, finding, "rejected")
    response = client.post(f"{base}/send", headers=REVIEWER, json={
        "request_id": request["request_id"], "request_text": request["request_text"]})
    assert response.status_code == 409


def test_cannot_complete_with_undecided_or_accepted_findings(client):
    case_id, _ = submit(client, "03-date-of-birth-conflict")
    url = f"/api/review/cases/{case_id}/complete"
    assert client.post(url, headers=REVIEWER).status_code == 409
    decide(client, review(client, case_id)["findings"][0])
    assert client.post(url, headers=REVIEWER).status_code == 409


def test_ai_never_changes_status_beyond_review(client):
    for slug in ("01-clean", "11-injected-instruction"):
        case_id, _ = submit(client, slug)
        assert review(client, case_id)["status"] == "in_review"


def test_access_is_checked(client):
    first, first_headers = create(client, CASES["01-clean"])
    second, _ = create(client, CASES["01-clean"])
    assert client.get(f"/api/cases/{first}").status_code == 404
    assert client.get(f"/api/cases/{second}", headers=first_headers).status_code == 404
    assert client.get("/api/review/cases").status_code == 401
    assert client.get("/api/review/cases", headers={"X-Reviewer-Token": "no"}).status_code == 401
    assert client.get("/api/review/cases", headers=first_headers).status_code == 401


def test_reviewer_endpoints_are_closed_without_a_configured_token(client, monkeypatch):
    monkeypatch.setenv("REVIEWER_TOKEN", "")
    assert client.get("/api/review/cases").status_code == 503


@pytest.mark.parametrize("change", [
    {"full_name": ""},
    {"date_of_birth": "2999-01-01"},
    {"date_of_birth": "not a date"},
    {"email": "wrong"},
    {"address": "line one\nline two"},
    {"status": "complete"},
])
def test_invalid_application_is_rejected(client, change):
    body = {**CASES["01-clean"]["application"], **change}
    assert client.post("/api/cases", json=body).status_code == 422


def test_invalid_uploads_are_rejected(client):
    case_id, headers = create(client, CASES["01-clean"])
    pdf = make_pdf(CASES["01-clean"]["identity_proof"])
    kind = "identity_proof"
    assert upload(client, case_id, headers, kind, b"hello", "a.pdf").status_code == 415
    assert upload(client, case_id, headers, kind, pdf, "a.exe").status_code == 415
    big = b"%PDF-" + b"0" * (5 * 1024 * 1024)
    assert upload(client, case_id, headers, kind, big).status_code == 413
    assert upload(client, case_id, headers, "passport", pdf).status_code == 422


def test_file_name_cannot_escape_the_upload_folder(client, tmp_path):
    case_id, headers = create(client, CASES["01-clean"])
    pdf = make_pdf(CASES["01-clean"]["identity_proof"])
    response = upload(client, case_id, headers, "identity_proof", pdf, "../../evil.pdf")
    assert response.json()["documents"][0]["filename"] == "evil.pdf"
    stored = list((tmp_path / "uploads").iterdir())
    assert len(stored) == 1 and stored[0].name.startswith("DOC-")


def test_damaged_pdf_becomes_a_finding(client):
    case_id, headers = create(client, CASES["01-clean"])
    declare(client, case_id, headers, CASES["01-clean"]["kyc"])
    upload(client, case_id, headers, "identity_proof", b"%PDF-1.4 broken")
    assert client.post(f"/api/cases/{case_id}/check", headers=headers).status_code == 200
    rules = sorted(f["rule_id"] for f in review(client, case_id)["findings"])
    assert rules == ["R1", "R7"]


def test_cannot_upload_or_resubmit_while_in_review(client):
    case_id, headers = submit(client, "01-clean")
    pdf = make_pdf(CASES["01-clean"]["identity_proof"])
    assert upload(client, case_id, headers, "identity_proof", pdf).status_code == 409
    assert client.post(f"/api/cases/{case_id}/check", headers=headers).status_code == 409


def test_unknown_ids_and_document_download(client):
    assert client.get("/api/review/cases/NOPE", headers=REVIEWER).status_code == 404
    assert client.patch("/api/review/findings/NOPE", headers=REVIEWER,
                        json={"decision": "accepted"}).status_code == 404
    case_id, _ = submit(client, "01-clean")
    document = review(client, case_id)["documents"][0]
    url = f"/api/review/documents/{document['document_id']}/file"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=REVIEWER).content.startswith(b"%PDF-")


@pytest.mark.parametrize("change", [
    {"accepted": False},
    {"annual_income": "lots"},
    {"signature_name": ""},
    {"approved": True},
])
def test_invalid_declaration_is_rejected(client, change):
    case_id, headers = create(client, CASES["01-clean"])
    body = {**CASES["01-clean"]["kyc"], **change}
    assert declare(client, case_id, headers, body).status_code == 422


def test_declaration_is_locked_during_review_and_shown_to_reviewer(client):
    case_id, headers = submit(client, "16-explanation-needed")
    kyc = CASES["16-explanation-needed"]["kyc"]
    assert declare(client, case_id, headers, kyc).status_code == 409
    seen = review(client, case_id)
    assert seen["kyc"]["politically_exposed"] is True
    assert [f["rule_id"] for f in seen["findings"]] == ["R10"]
    assert seen["submitted_at"] and len(seen["document_history"]) == 2
