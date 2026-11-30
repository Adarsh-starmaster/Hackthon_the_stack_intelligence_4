"""Request and response shapes shared with the frontend."""

from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

CaseStatus = Literal["submitted", "in_review", "needs_information", "complete"]
DocumentType = Literal["identity_proof", "address_proof"]
AccountType = Literal["savings", "current"]
IncomeBand = Literal["under_3_lakh", "3_to_10_lakh", "10_to_25_lakh", "over_25_lakh"]
FundsSource = Literal["salary", "business", "savings", "pension", "family", "other"]


class ApplicationForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    full_name: str = Field(min_length=2, max_length=100)
    date_of_birth: date
    address: str = Field(min_length=5, max_length=250)
    email: str = Field(max_length=120, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: str = Field(min_length=7, max_length=20, pattern=r"^[0-9+()\- ]+$")

    account_type: AccountType = "savings"

    @field_validator("full_name", "address")
    @classmethod
    def single_line(cls, value):
        if not value.isprintable():
            raise ValueError("must be a single line of text")
        return value

    @field_validator("date_of_birth")
    @classmethod
    def plausible_birth_date(cls, value):
        if value >= date.today() or value.year < 1900:
            raise ValueError("must be a past date after 1900")
        return value


class KycDeclaration(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    occupation: str = Field(min_length=2, max_length=80)
    annual_income: IncomeBand
    source_of_funds: FundsSource
    politically_exposed: bool
    foreign_tax_resident: bool
    additional_details: str = Field(default="", max_length=500)
    signature_name: str = Field(min_length=2, max_length=100)
    accepted: Literal[True]

    @field_validator("occupation", "signature_name")
    @classmethod
    def single_line(cls, value):
        if not value.isprintable():
            raise ValueError("must be a single line of text")
        return value


class KycOut(BaseModel):
    occupation: str
    annual_income: str
    source_of_funds: str
    politically_exposed: bool
    foreign_tax_resident: bool
    additional_details: str
    signature_name: str
    accepted: bool
    updated_at: str


class ApplicationOut(BaseModel):
    full_name: str
    date_of_birth: str
    address: str
    email: str
    phone: str
    account_type: str


class DocumentOut(BaseModel):
    document_id: str
    document_type: str
    filename: str
    processing_status: str
    size_bytes: int
    uploaded_at: str


class CaseCreated(BaseModel):
    case_id: str
    access_code: str
    status: CaseStatus


class ApplicantCase(BaseModel):
    """What the applicant sees. Findings are deliberately absent."""

    case_id: str
    status: CaseStatus
    application: ApplicationOut
    kyc: Optional[KycOut]
    documents: List[DocumentOut]
    request_message: Optional[str] = None
    request_sent_at: Optional[str] = None


class CaseSummary(BaseModel):
    case_id: str
    applicant_label: str
    status: CaseStatus
    created_at: str
    check_round: int
    finding_count: int
    pending_count: int
    account_type: str
    submitted_at: Optional[str]
    document_count: int


class Evidence(BaseModel):
    source_type: str
    document_id: Optional[str]
    field_name: str
    field_value: str
    source_quote: str
    page_number: Optional[int]
    verified: bool


class Finding(BaseModel):
    finding_id: str
    rule_id: str
    field_name: str
    finding_type: str
    severity: str
    explanation: str
    applicant_text: str
    source: str
    status: Literal["pending", "accepted", "rejected"]
    reviewer_note: str
    evidence: List[Evidence]


class ReviewDocument(DocumentOut):
    extraction_mode: str
    is_current: bool


class CorrectionRequest(BaseModel):
    request_id: str
    request_text: str
    status: str
    drafted_by: str
    created_at: str
    sent_at: Optional[str]


class AuditEvent(BaseModel):
    actor_label: str
    action: str
    details: str
    created_at: str


class ReviewCase(BaseModel):
    case_id: str
    status: CaseStatus
    check_round: int
    ai_mode: str
    application: ApplicationOut
    kyc: Optional[KycOut]
    submitted_at: Optional[str]
    documents: List[ReviewDocument]
    document_history: List[ReviewDocument]
    fields: List[Evidence]
    findings: List[Finding]
    request: Optional[CorrectionRequest]
    previous_requests: List[CorrectionRequest]
    audit: List[AuditEvent]


class Decision(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    decision: Literal["accepted", "rejected"]
    note: str = Field(default="", max_length=500)


class SendRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    request_id: str
    request_text: str = Field(min_length=10, max_length=6000)
