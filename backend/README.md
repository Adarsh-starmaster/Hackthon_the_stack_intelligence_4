# Backend: KYC onboarding API

FastAPI service for the document correction loop. Fictional bank, synthetic data only.

## Setup (Windows PowerShell)

Run every command from the **project root** (the folder that contains `backend`).
The folder name must be lowercase `backend`.

```powershell
python -m venv backend\.venv
```

```powershell
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

```powershell
Copy-Item backend\.env.example backend\.env
```

Edit `backend\.env` and set `REVIEWER_TOKEN` to a long random string. Then start the server:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

API test page: http://localhost:8000/docs

## Tests, sample data and evaluation

```powershell
backend\.venv\Scripts\python.exe -m pytest backend
```

```powershell
backend\.venv\Scripts\python.exe -m backend.synthetic.generate
```

```powershell
backend\.venv\Scripts\python.exe -m backend.evaluate
```

## Using Gemini

Set `AI_MODE=gemini`, `GEMINI_API_KEY` and `GEMINI_MODEL` in `backend\.env`, restart,
and run the evaluation again. In this mode the extracted document text and the
compared names and addresses are sent to Google. **Use synthetic data only.**

## API contract

Applicant requests after creation send the header `X-Access-Code`.
Reviewer requests send `X-Reviewer-Token`.

| Method and path | Body | Result |
|---|---|---|
| `GET /api/health` | none | `status`, `ai_mode` |
| `POST /api/cases` | JSON `full_name`, `date_of_birth` (YYYY-MM-DD), `address`, `email`, `phone` | `case_id`, `access_code` (shown once) |
| `GET /api/cases/{id}` | none | Status, form, documents, sent request |
| `PUT /api/cases/{id}` | Same JSON as create | Updated case |
| `POST /api/cases/{id}/documents` | Form data `document_type` (`identity_proof` or `address_proof`), `file` (PDF, 5 MB maximum) | Updated case |
| `POST /api/cases/{id}/check` | none | Runs checks; status becomes `in_review` |
| `GET /api/review/cases` | none | Case list with finding counts |
| `GET /api/review/cases/{id}` | none | Findings, evidence, request, audit log |
| `GET /api/review/documents/{id}/file` | none | The PDF |
| `PATCH /api/review/findings/{id}` | `decision` (`accepted` or `rejected`), optional `note` | Review view |
| `POST /api/review/cases/{id}/draft` | none | Review view with a draft |
| `POST /api/review/cases/{id}/send` | `request_id`, `request_text` | Status becomes `needs_information` |
| `POST /api/review/cases/{id}/complete` | none | Status becomes `complete` |

Errors: `401` bad reviewer token, `404` unknown case or wrong access code, `409` action not
allowed in this state, `413` file too large, `415` not a PDF, `422` invalid input.

## Status flow

| Status | Suggested screen label | Next |
|---|---|---|
| `submitted` | Not yet sent | Applicant uploads and calls `check` |
| `in_review` | With a reviewer | Reviewer decides, then sends a request or completes |
| `needs_information` | Action needed | Applicant corrects and calls `check` again |
| `complete` | Checks complete | End. This is not an account approval |

## Implemented and simulated

| Implemented | Simulated or not included |
|---|---|
| API, SQLite storage, PDF text reading, rules, matching, review loop, audit log | Bank systems, customers and documents |
| Gemini integration (not yet run against the real service) | `AI_MODE=mock`: label-based reading and a similarity score, not a model |
| Quote verification, schema checks, draft checks with template fallback | Login: one shared reviewer token and a per-case code |

## Assumptions

- R1 to R7 are invented for a fictional bank. They are not KYC regulation.
- The application form is typed into the app, not uploaded as a PDF.
- Both identity proof and address proof are required; each is one text-based PDF.
- Age 18 or over. Identity proof expiring today is still valid.
- Address proof may be up to 3 calendar months old.
- Slash and hyphen dates are day first (`03/04/2026` is 3 April).
- `st` means "street" and `dr` means "drive" in addresses.
- One reviewer role. `complete` is a human decision; the API has no approve or reject.

## Known limitations

- No OCR: scans and photos are flagged as unreadable.
- The mock only reads `Label: value` lines, so its evaluation score says nothing about a real model.
- Quote verification proves a value is in the document, not that it is the right field.
- Document type is not detected; a wrong file shows up as missing fields.
- No rate limiting, user accounts, access-code expiry, encryption at rest or data deletion.
- The 5 MB limit is applied after the upload has been received.
- A draft edited by the reviewer is sent as written, without further checks.
- Seeded cases from `seed_database.py` have no form data or access code and are for database demos only.
