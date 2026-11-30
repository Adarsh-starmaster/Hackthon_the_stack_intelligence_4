// Mirrors backend/schemas.py.
export type CaseStatus = 'submitted' | 'in_review' | 'needs_information' | 'complete';
export type DocumentType = 'identity_proof' | 'address_proof';

export interface Application {
  full_name: string;
  date_of_birth: string;
  address: string;
  email: string;
  phone: string;
  account_type: string;
}

export interface Kyc {
  occupation: string;
  annual_income: string;
  source_of_funds: string;
  politically_exposed: boolean;
  foreign_tax_resident: boolean;
  additional_details: string;
  signature_name: string;
  accepted: boolean;
  updated_at?: string;
}

export interface BankDocument {
  document_id: string;
  document_type: DocumentType;
  filename: string;
  processing_status: string;
  size_bytes: number;
  uploaded_at: string;
  extraction_mode?: string;
  is_current?: boolean;
}

export interface ApplicantCase {
  case_id: string;
  status: CaseStatus;
  application: Application;
  kyc: Kyc | null;
  documents: BankDocument[];
  request_message: string | null;
  request_sent_at: string | null;
}

export interface CaseSummary {
  case_id: string;
  applicant_label: string;
  status: CaseStatus;
  created_at: string;
  submitted_at: string | null;
  account_type: string;
  check_round: number;
  document_count: number;
  finding_count: number;
  pending_count: number;
}

export interface Evidence {
  source_type: 'application_form' | 'kyc_declaration' | 'document';
  document_id: string | null;
  field_name: string;
  field_value: string;
  source_quote: string;
  page_number: number | null;
  verified: boolean;
}

export interface Finding {
  finding_id: string;
  rule_id: string;
  field_name: string;
  finding_type: string;
  severity: 'info' | 'low' | 'medium' | 'high';
  explanation: string;
  applicant_text: string;
  source: 'rule' | 'lookup' | 'ai' | 'mock';
  status: 'pending' | 'accepted' | 'rejected';
  reviewer_note: string;
  evidence: Evidence[];
}

export interface CorrectionRequest {
  request_id: string;
  request_text: string;
  status: string;
  drafted_by: string;
  created_at: string;
  sent_at: string | null;
}

export interface ReviewCase {
  case_id: string;
  status: CaseStatus;
  check_round: number;
  ai_mode: string;
  submitted_at: string | null;
  application: Application;
  kyc: Kyc | null;
  documents: BankDocument[];
  document_history: BankDocument[];
  fields: Evidence[];
  findings: Finding[];
  request: CorrectionRequest | null;
  previous_requests: CorrectionRequest[];
  audit: { actor_label: string; action: string; details: string; created_at: string }[];
}
