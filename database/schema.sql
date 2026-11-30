-- SQLite schema for the onboarding prototype. Synthetic data only.

CREATE TABLE IF NOT EXISTS cases (
    case_id          TEXT PRIMARY KEY,
    applicant_label  TEXT NOT NULL,
    status           TEXT NOT NULL DEFAULT 'submitted'
                     CHECK (status IN ('submitted','in_review','needs_information','complete')),
    full_name        TEXT NOT NULL DEFAULT '',
    date_of_birth    TEXT NOT NULL DEFAULT '',
    address          TEXT NOT NULL DEFAULT '',
    email            TEXT NOT NULL DEFAULT '',
    phone            TEXT NOT NULL DEFAULT '',
    account_type     TEXT NOT NULL DEFAULT 'savings'
                     CHECK (account_type IN ('savings','current')),
    access_code_hash TEXT NOT NULL DEFAULT '',
    check_round      INTEGER NOT NULL DEFAULT 0,
    created_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    submitted_at     TEXT
);

CREATE TABLE IF NOT EXISTS kyc_declarations (
    case_id              TEXT PRIMARY KEY REFERENCES cases(case_id) ON DELETE CASCADE,
    occupation           TEXT NOT NULL,
    annual_income        TEXT NOT NULL,
    source_of_funds      TEXT NOT NULL,
    politically_exposed  INTEGER NOT NULL CHECK (politically_exposed IN (0,1)),
    foreign_tax_resident INTEGER NOT NULL CHECK (foreign_tax_resident IN (0,1)),
    additional_details   TEXT NOT NULL DEFAULT '',
    signature_name       TEXT NOT NULL,
    accepted             INTEGER NOT NULL CHECK (accepted = 1),
    updated_at           TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS documents (
    document_id       TEXT PRIMARY KEY,
    case_id           TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    document_type     TEXT NOT NULL CHECK (document_type IN ('identity_proof','address_proof')),
    filename          TEXT NOT NULL,
    stored_name       TEXT NOT NULL,
    size_bytes        INTEGER NOT NULL DEFAULT 0,
    processing_status TEXT NOT NULL DEFAULT 'received'
                      CHECK (processing_status IN ('received','processed','failed')),
    extraction_mode   TEXT NOT NULL DEFAULT '',
    is_current        INTEGER NOT NULL DEFAULT 1,
    uploaded_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS field_observations (
    observation_id TEXT PRIMARY KEY,
    case_id        TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    document_id    TEXT REFERENCES documents(document_id) ON DELETE CASCADE,
    source_type    TEXT NOT NULL
                   CHECK (source_type IN ('application_form','kyc_declaration','document')),
    field_name     TEXT NOT NULL,
    field_value    TEXT NOT NULL,
    source_quote   TEXT NOT NULL,
    page_number    INTEGER,
    verified       INTEGER NOT NULL DEFAULT 1,
    check_round    INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS findings (
    finding_id     TEXT PRIMARY KEY,
    case_id        TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    check_round    INTEGER NOT NULL,
    rule_id        TEXT NOT NULL,
    field_name     TEXT NOT NULL,
    finding_type   TEXT NOT NULL CHECK (finding_type IN (
                       'missing_information','field_mismatch','likely_harmless_variation',
                       'material_conflict','expired_document','unreadable_information')),
    severity       TEXT NOT NULL CHECK (severity IN ('info','low','medium','high')),
    explanation    TEXT NOT NULL,
    applicant_text TEXT NOT NULL,
    source         TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'pending'
                   CHECK (status IN ('pending','accepted','rejected')),
    reviewer_label TEXT,
    reviewer_note  TEXT NOT NULL DEFAULT '',
    created_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS finding_evidence (
    finding_id     TEXT NOT NULL REFERENCES findings(finding_id) ON DELETE CASCADE,
    observation_id TEXT NOT NULL REFERENCES field_observations(observation_id) ON DELETE CASCADE,
    PRIMARY KEY (finding_id, observation_id)
);

CREATE TABLE IF NOT EXISTS requests (
    request_id   TEXT PRIMARY KEY,
    case_id      TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    request_text TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','sent','cancelled')),
    drafted_by   TEXT NOT NULL DEFAULT '',
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    sent_at      TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
    audit_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id     TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    actor_label TEXT NOT NULL,
    action      TEXT NOT NULL,
    details     TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_documents_case ON documents(case_id);
CREATE INDEX IF NOT EXISTS idx_findings_case ON findings(case_id, check_round, status);
CREATE INDEX IF NOT EXISTS idx_observations_case ON field_observations(case_id, check_round);
