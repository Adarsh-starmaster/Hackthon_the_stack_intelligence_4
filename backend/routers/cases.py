"""Applicant endpoints."""

import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from backend import auth, schemas
from backend.config import get_settings
from backend.services.ai import AIError, MockAI, get_ai
from backend.services.documents import UnreadableDocument, read_pdf
from backend.services.rules import new_id, run_check
from database import repository as store

router = APIRouter(prefix="/api/cases", tags=["applicant"])


def application_of(case):
    keys = ("full_name", "date_of_birth", "address", "email", "phone", "account_type")
    return {k: case[k] for k in keys}


def applicant_view(data):
    case = data["case"]
    sent = next((r for r in data["requests"] if r["status"] == "sent"), None)
    show = sent if case["status"] == "needs_information" else None
    return {
        "case_id": case["case_id"],
        "status": case["status"],
        "application": application_of(case),
        "kyc": data["kyc"],
        "documents": data["documents"],
        "request_message": show["request_text"] if show else None,
        "request_sent_at": show["sent_at"] if show else None,
    }


def form_values(form):
    values = form.model_dump()
    values["date_of_birth"] = form.date_of_birth.isoformat()
    return values


@router.post("", response_model=schemas.CaseCreated, status_code=201)
def create_case(form: schemas.ApplicationForm):
    case_id = f"CASE-{uuid.uuid4().hex[:12].upper()}"
    code = auth.new_access_code()
    store.create_case(get_settings().database_path, case_id, form_values(form),
                      auth.hash_code(code))
    return {"case_id": case_id, "access_code": code, "status": "submitted"}


@router.get("/{case_id}", response_model=schemas.ApplicantCase)
def get_case(data=Depends(auth.require_applicant)):
    return applicant_view(data)


@router.put("/{case_id}", response_model=schemas.ApplicantCase)
def update_case(case_id: str, form: schemas.ApplicationForm,
                data=Depends(auth.require_applicant)):
    path = get_settings().database_path
    store.update_form(path, case_id, form_values(form))
    return applicant_view(store.load_case(path, case_id))


@router.put("/{case_id}/kyc", response_model=schemas.ApplicantCase)
def save_kyc(case_id: str, kyc: schemas.KycDeclaration,
             data=Depends(auth.require_applicant)):
    path = get_settings().database_path
    store.save_kyc(path, case_id, kyc.model_dump())
    return applicant_view(store.load_case(path, case_id))


@router.post("/{case_id}/documents", response_model=schemas.ApplicantCase, status_code=201)
def upload_document(case_id: str,
                    document_type: schemas.DocumentType = Form(...),
                    file: UploadFile = File(...),
                    data=Depends(auth.require_applicant)):
    settings = get_settings()
    content = file.file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(413, "The file is larger than 5 MB.")
    name = (file.filename or "").replace("\\", "/").split("/")[-1]
    name = "".join(c for c in name if c.isprintable())[-100:]
    if not name.lower().endswith(".pdf") or not content.startswith(b"%PDF-"):
        raise HTTPException(415, "Only PDF files are accepted.")

    document_id = new_id("DOC")
    # The stored name is generated here; the applicant's file name is never a path.
    stored_name = f"{document_id}.pdf"
    settings.upload_folder.mkdir(parents=True, exist_ok=True)
    target = settings.upload_folder / stored_name
    target.write_bytes(content)
    try:
        store.save_document(settings.database_path, case_id, document_id,
                            document_type, name, stored_name, len(content))
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return applicant_view(store.load_case(settings.database_path, case_id))


class UnavailableAI(MockAI):
    """Used when Gemini cannot start, so the reviewer is told AI did not run."""

    mode = "unavailable"

    def __init__(self, reason):
        self.reason = reason

    def extract(self, document_type, pages):
        raise AIError(self.reason)

    def classify(self, kind, first, second):
        raise AIError(self.reason)


@router.post("/{case_id}/check", response_model=schemas.ApplicantCase)
def submit_for_check(case_id: str, data=Depends(auth.require_applicant)):
    """Submit (or resubmit) the application and run all checks."""
    settings = get_settings()
    case = data["case"]
    if case["status"] not in ("submitted", "needs_information"):
        raise store.Conflict("This application is already with a reviewer or complete.")

    documents = {}
    for row in data["documents"]:
        entry = {"document_id": row["document_id"], "pages": [], "error": ""}
        try:
            content = (settings.upload_folder / row["stored_name"]).read_bytes()
            entry["pages"] = read_pdf(content, settings.max_pages)
        except OSError:
            entry["error"] = "The stored file is missing."
        except UnreadableDocument as error:
            entry["error"] = str(error)
        documents[row["document_type"]] = entry

    try:
        ai = get_ai(settings)
    except AIError as error:
        ai = UnavailableAI(str(error))
    result = run_check(case, data["kyc"], documents, ai)
    store.save_check(settings.database_path, case, data["kyc"],
                     [d["document_id"] for d in documents.values()], result)
    return applicant_view(store.load_case(settings.database_path, case_id))
