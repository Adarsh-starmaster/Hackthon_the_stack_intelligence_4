# Database

SQLite, built into Python. No database server is needed.

| File | Role |
|---|---|
| `schema.sql` | Table definitions |
| `connection.py` | Opens and creates the database |
| `repository.py` | Every query; related changes run in one transaction |
| `data/onboarding.db` | The data (created on first start, not committed) |
| `data/uploads/` | Uploaded PDFs (not committed) |
| `tests/` | Schema and transaction tests |

```powershell
backend\.venv\Scripts\python.exe -m database.connection
```

![Database tables](../docs/diagrams/data-model.svg)

| Table | Stores |
|---|---|
| `cases` | Account form, status, hashed access code, check round |
| `kyc_declarations` | Declared answers and signature name |
| `documents` | File details; replaced versions are kept |
| `field_observations` | Value, source quote, page, verification result |
| `findings` | Rule, severity, explanation, employee decision |
| `finding_evidence` | Which source text supports which finding |
| `requests` | Drafted, sent and cancelled messages |
| `audit_log` | Who did what, and when |

The database refuses unknown statuses and records that do not belong to a case.
Each resubmission creates a new check round, so earlier findings remain.
To start again, stop the backend and delete the `data` folder.
