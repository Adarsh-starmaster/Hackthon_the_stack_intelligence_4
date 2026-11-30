# Backend

Python and FastAPI. Run all commands from the project folder.

```powershell
backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
```

API test page: http://localhost:8000/docs

## Files

| File | Role |
|---|---|
| `main.py` | App, CORS, error handling |
| `config.py` | Settings from `backend/.env` |
| `auth.py` | Simulated access checks |
| `schemas.py` | Request and response validation |
| `routers/cases.py` | Customer endpoints |
| `routers/review.py` | Employee endpoints |
| `services/documents.py` | PDF text reading |
| `services/rules.py` | Rules and findings |
| `services/matching.py` | Date, name and address normalisation |
| `services/ai.py` | Gemini and mock AI, quote verification |
| `services/messages.py` | Request drafting and its checks |
| `evaluate.py` | Scores findings on the synthetic cases |
| `keystore.py`, `encrypt_key.py` | Encrypted storage for the API key |

## API

Customers send `X-Access-Code`. Employees send `X-Reviewer-Token`.

| Method and path | Purpose |
|---|---|
| `GET /api/health` | Status and AI mode |
| `POST /api/cases` | Create from the account form; returns `case_id` and `access_code` once |
| `GET /api/cases/{id}` | Customer view (never includes findings) |
| `PUT /api/cases/{id}` | Edit the account form |
| `PUT /api/cases/{id}/kyc` | Save the KYC declaration |
| `POST /api/cases/{id}/documents` | Upload `document_type` and `file` |
| `POST /api/cases/{id}/check` | Submit or resubmit |
| `GET /api/review/cases` | Queue |
| `GET /api/review/cases/{id}` | Findings, evidence, forms, documents, request, log |
| `GET /api/review/documents/{id}/file` | The PDF |
| `PATCH /api/review/findings/{id}` | Accept or reject |
| `POST /api/review/cases/{id}/draft` | Draft the request |
| `POST /api/review/cases/{id}/send` | Send it |
| `POST /api/review/cases/{id}/complete` | Close the checks |

Errors: `401` token, `404` unknown case or wrong code, `409` not allowed in this state,
`413` too large, `415` not a PDF, `422` invalid input.

## Security measures

- Input validated by schema; unknown fields refused.
- PDF extension and signature checked, 5 MB and 10 page limits, generated file names.
- Database queries use parameters.
- Employee endpoints are closed if no token is configured.
- A wrong access code and an unknown case give the same answer.
- Document text is treated as data: the model has no tools and cannot change a case.
