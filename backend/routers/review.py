"""Reviewer endpoints. All of them require the reviewer token."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from backend import auth, schemas
from backend.config import get_settings
from backend.routers.cases import application_of
from backend.services.ai import AIError, MockAI, get_ai
from backend.services.messages import draft_request
from backend.services.rules import new_id
from database import repository as store

router = APIRouter(prefix="/api/review", tags=["reviewer"],
                   dependencies=[Depends(auth.require_reviewer)])


def review_view(case_id):
    settings = get_settings()
    data = store.load_case(settings.database_path, case_id)
    case = data["case"]
    requests = data["requests"]
    # The current request: an open draft, or the one the applicant is acting on.
    current = None
    if requests and (requests[0]["status"] == "draft" or case["status"] == "needs_information"):
        current = requests[0]
    return {
        "case_id": case_id,
        "status": case["status"],
        "check_round": case["check_round"],
        "ai_mode": settings.ai_mode,
        "application": application_of(case),
        "kyc": data["kyc"],
        "submitted_at": case["submitted_at"],
        "documents": data["documents"],
        "document_history": data["document_history"],
        "fields": data["fields"],
        "findings": data["findings"],
        "request": current,
        "previous_requests": [r for r in requests if r is not current and r["status"] == "sent"],
        "audit": data["audit"],
    }


@router.get("/cases", response_model=List[schemas.CaseSummary])
def list_cases():
    return store.list_cases(get_settings().database_path)


@router.get("/cases/{case_id}", response_model=schemas.ReviewCase)
def get_case(case_id: str):
    return review_view(case_id)


@router.get("/documents/{document_id}/file", response_class=FileResponse)
def get_document_file(document_id: str):
    settings = get_settings()
    row = store.get_document(settings.database_path, document_id)
    path = settings.upload_folder / row["stored_name"]
    if not path.is_file():
        raise HTTPException(404, "Document file not found.")
    return FileResponse(path, media_type="application/pdf", filename=f"{document_id}.pdf",
                        content_disposition_type="inline")


@router.patch("/findings/{finding_id}", response_model=schemas.ReviewCase)
def decide_finding(finding_id: str, body: schemas.Decision):
    case_id = store.decide(get_settings().database_path, finding_id, body.decision, body.note)
    return review_view(case_id)


@router.post("/cases/{case_id}/draft", response_model=schemas.ReviewCase)
def draft(case_id: str):
    settings = get_settings()
    case, accepted = store.accepted_for_draft(settings.database_path, case_id)
    try:
        ai = get_ai(settings)
    except AIError:
        ai = MockAI()  # the template fallback is used
    text, drafted_by = draft_request(case["full_name"], accepted, ai)
    store.save_draft(settings.database_path, case_id, new_id("REQ"), text, drafted_by,
                     [f["finding_id"] for f in accepted])
    return review_view(case_id)


@router.post("/cases/{case_id}/send", response_model=schemas.ReviewCase)
def send(case_id: str, body: schemas.SendRequest):
    store.send_request(get_settings().database_path, case_id, body.request_id,
                       body.request_text)
    return review_view(case_id)


@router.post("/cases/{case_id}/complete", response_model=schemas.ReviewCase)
def complete(case_id: str):
    store.complete_case(get_settings().database_path, case_id)
    return review_view(case_id)
