# Database API handoff

## Connection

- Database: SQLite
- Local path: `backend/data/onboarding.db`
- Foreign keys: enabled
- Database file: not committed

## Initialization

Call `init_database()` before handling requests.

## Case operations

- `add_case(case_id, applicant_label)`
- `get_case(case_id)`
- `list_cases()`

## Document operations

- `add_document(...)`

## Evidence operations

- `add_field_observation(...)`
- `link_finding_to_evidence(...)`
- `get_finding_evidence(finding_id)`

## Finding operations

- `add_finding(...)`
- `get_case_findings(case_id)`
- `set_finding_decision(...)`
- `get_accepted_findings(case_id)`

## Request operations

- `create_request(...)`
- `get_request(case_id)`

## Audit operations

- `add_audit_event(...)`
- `get_audit_log(case_id)`

## API layer

The API uses `store.py`, which runs multi-step changes in one transaction.
`init_database()` also adds these columns to new and existing databases:

| Table | Added columns |
|---|---|
| `cases` | form fields, `access_code_hash`, `check_round` |
| `documents` | `stored_name`, `is_current`, `uploaded_at`, `extraction_mode` |
| `field_observations` | `verified`, `check_round` |
| `findings` | `rule_id`, `source`, `applicant_text`, `reviewer_note`, `check_round` |
| `requests` | `drafted_by`, `sent_at` |

Each check creates a new round. Earlier findings are kept for history.
