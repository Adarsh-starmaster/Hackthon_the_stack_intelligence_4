# Frontend

React, TypeScript, Vite and Tailwind CSS, with a dark theme.

```powershell
npm --prefix frontend ci
```

```powershell
npm --prefix frontend run dev
```

```powershell
npm --prefix frontend run build
```

Runs on http://localhost:5173. Set `VITE_API_BASE_URL` in `frontend/.env` only if the
backend is not at `http://localhost:8000/api`.

## Screens

| Route | Side | Purpose |
|---|---|---|
| `/` | Both | Choose customer or employee |
| `/apply` | Customer | Account opening form |
| `/track` | Customer | Return with case ID and access code |
| `/my` | Customer | KYC declaration, uploads, status, request, resubmit |
| `/employee` | Employee | Sign in |
| `/employee/cases` | Employee | Received applications, refreshing every 4 seconds |
| `/employee/cases/:caseId` | Employee | Findings view (evidence, documents, request, activity log) and Full application view (all forms, documents and extracted details) |

## How it is organised

| File | Role |
|---|---|
| `src/api.ts` | All calls to the backend and the simulated session |
| `src/types.ts` | Response shapes, mirroring `backend/schemas.py` |
| `src/components/` | Forms and shared elements |
| `src/pages/customer/`, `src/pages/employee/` | One file per screen |

## How a file travels from customer to employee

1. The customer picks a PDF on `/my`; the browser sends it with the access code.
2. The backend validates it, gives it a new file name and records it in `documents`.
3. The customer submits; the case becomes `in_review`.
4. The employee queue picks it up on its next refresh.
5. The employee opens the PDF; the browser fetches it with the reviewer token.

Sign-in details are kept in `sessionStorage`, so each tab has its own session.
