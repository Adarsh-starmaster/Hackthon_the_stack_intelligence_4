# Synthetic data

Every person, address, ID number and document here is invented.

| File | Role |
|---|---|
| `cases.py` | 16 cases with planted issues, and the PDF generator |
| `generate.py` | Writes PDFs and form values to `output/` |
| `seed_demo.py` | Adds seven applications in different stages |

```powershell
backend\.venv\Scripts\python.exe -m sample_data.generate
```

```powershell
backend\.venv\Scripts\python.exe -m sample_data.seed_demo --reset
```

Dates are calculated from today. Regenerate on the day you present.

| Case | Planted issue |
|---|---|
| 01-clean | None |
| 02-missing-address-proof | Missing document |
| 03-date-of-birth-conflict | Different date of birth |
| 04-expired-identity | Expired ID |
| 05-old-address-proof | Address proof too old |
| 06-harmless-address | "Rd" for "Road" and capital letters |
| 07-different-address | Different house number |
| 08-different-name | Different name on ID |
| 09-under-age | Applicant under 18 |
| 10-unreadable-identity | No readable text |
| 11-injected-instruction | Text telling the AI to approve, plus a date conflict |
| 12-several-problems | Three problems and one harmless variation |
| 13-two-birth-dates | Two dates of birth on one ID |
| 14-missing-declaration | No KYC declaration |
| 15-wrong-signature | Signature name differs |
| 16-explanation-needed | Political exposure without explanation |

Seeded applicants' sign-in details are written to `database/data/demo_access.txt`.
