<div align="center">

# 🏦 The Stack Intelligence

### Customer Onboarding Hackathon · Banking Sector

**One clear request instead of several rounds of back-and-forth.**

`Retail Banking` · `KYC & Account Opening` · `Working Prototype` · `Synthetic Data Only`

</div>

---

## 📑 Contents

1. [Team](#-team)
2. [At a Glance](#-at-a-glance)
3. [Evidence Labels and Context](#-evidence-labels-and-context)
4. [Choosing the Problem](#-choosing-the-problem)
5. [The Selected Problem](#-the-selected-problem)
6. [Our Solution](#-our-solution)
7. [Architecture](#-architecture)
8. [Workflow](#-workflow)
9. [Who Does What](#-who-does-what)
10. [Technology Stack](#-technology-stack)
11. [Banking Rules](#-banking-rules)
12. [Security and API Keys](#-security-and-api-keys)
13. [Getting Started](#-getting-started)
14. [Demonstration Script](#-demonstration-script)
15. [Testing and Results](#-testing-and-results)
16. [Implemented and Simulated](#-implemented-and-simulated)
17. [Limitations and Next Steps](#-limitations-and-next-steps)
18. [Project Structure](#-project-structure)

---

## 👥 Team

**Team name:** The Stack Intelligence

| # | Name | Role |
|:-:|:--|:--|
| 1 | Aarav Nautiyal | Backend Development |
| 2 | Rachit | Frontend Development |
| 3 | Nancy Bansal |
| 4 | Adarsh Singh |

---

## ⚡ At a Glance

| | |
|:--|:--|
| **Sector** | Retail banking (fictional bank) |
| **Journey** | An individual opens an account, including KYC document checks |
| **Problem** | Document mismatches that lead to repeated correction requests |
| **Who is affected** | Applicants and onboarding reviewers (bank employees) |
| **What we built** | A customer portal, an employee portal, an API, a database and an AI component |
| **AI's role** | Reads documents, suggests and drafts. It **recommends only** |
| **Human's role** | An employee accepts or rejects every finding and sends every message |

---

## 🏷 Evidence Labels and Context

| Label | Meaning |
|:--|:--|
| 🔵 **Given** | Supplied in the challenge brief |
| 🟢 **Researched** | Supported by a source our team has found |
| 🟡 **Assumption** | A condition we chose for this exercise |
| 🟣 **Hypothesis** | Something we believe but still need to validate |

> [!IMPORTANT]
> We have **no Researched evidence yet**. Our claims about the problem are hypotheses, and we present them as such.

| Statement | Label |
|:--|:-:|
| A fictional organisation offers services to individual customers. | 🔵 Given |
| Onboarding may begin on a website or with help from an employee. | 🔵 Given |
| Customers may provide documents, which may be reviewed. | 🔵 Given |
| A customer receives an outcome or a request for further action. | 🔵 Given |
| The sector, regulations, systems and business rules are unspecified. | 🔵 Given |
| The organisation is a retail bank opening accounts for individuals. | 🟡 Assumption |

---

## 🔍 Choosing the Problem

We shortlisted three problems.

### Candidate 1 · The Document Correction Loop ✅ _Selected_

| | |
|:--|:--|
| **Problem** | Submitted documents do not match application details, and reviewers must spot and explain each issue manually |
| **Who experiences it** | Reviewers and applicants |
| **Why it may matter** 🟣 | Repeated requests, longer turnaround and applicants who do not know what to do next |
| **Support** 🔵 | The brief's journey includes submission, review and further requests. This shows the step exists, **not** that the problem is frequent |
| **Assumed** 🟡 | Applications need forms, identity proof and address proof, compared by hand |
| **Unknown** | How often mismatches occur, how many rounds follow and how long they take |

### Candidate 2 · Lost Context Between Assisted and Digital Onboarding ⏸ _Parked_

> _"How might we ensure a seamless transition between employee-assisted and digital customer onboarding so that customers don't have to repeatedly provide information or explain their requirements?"_

| | |
|:--|:--|
| **Problem** | A customer starts with an employee, switches online, and the context does not carry over |
| **Who experiences it** | Applicants and onboarding employees |
| **Why it may matter** 🟣 | Customers may repeat information or restart steps, and details may be lost |
| **Support** 🔵 | The brief says onboarding may start digitally or with an employee. It does **not** say context is lost |
| **Assumed** 🟡 | Employees record notes and customers continue online afterwards |
| **Unknown** | How often customers switch channels and what is actually lost |
| **Possible response** | _OnboardSync_: AI structures employee notes, flags uncertain details and lets the customer confirm them |

### Candidate 3 · Fragmented Channels and Legacy Checks ⏸ _Parked_

| | |
|:--|:--|
| **Problem** | Intake channels, document records and legacy checks are disconnected, so teams piece context together manually |
| **Who experiences it** | Reviewers, assisted agents, integration engineers and applicants |
| **Why it may matter** 🟣 | Duplicate requests, slower turnaround and solutions that struggle beyond demos |
| **Support** 🔵 | The brief says several teams and systems may be involved. It does **not** call them fragmented |
| **Assumed** 🟡 | Several systems hold parts of one application; legacy checks can be simulated |
| **Unknown** | The real system landscape, integration limits and where handoffs fail |

### Comparison

| Criterion | 1. Correction loop ✅ | 2. Lost context | 3. Fragmented systems |
|:--|:--|:--|:--|
| **Users** | Clear: reviewer and applicant | Clear: applicant and employee | Many groups, broad focus |
| **Fit for AI** | Extraction, comparison, drafting | Mainly structuring notes | Mostly integration work |
| **Rules vs AI** | Clear boundary | Clear but narrow | Depends on unknown systems |
| **Testable in the time** | Issues can be planted in synthetic cases | Captured facts can be checked | Hard to test realistically with mocks |
| **Main risk** | Document extraction takes too long | Seen as form pre-filling | Scope too large |

_These are team judgements, not measured results._

### Why we chose Candidate 1

- ✔️ A **focused slice** of the journey with a visible before and after.
- ✔️ AI has a **useful but limited role**, while important rules stay fixed.
- ✔️ It can be **tested** against cases with known correct answers.
- ✔️ It connects **document checking** with **applicant communication**.
- ⚠️ Document checking is a common idea, so we focus on the full **resolution loop**: evidence, decision, one request, resubmission and recheck.

### Why not the other two

| Parked | Why not now | What we would do next |
|:--|:--|:--|
| **Candidate 2** | AI's role is narrow, and we must first show that a shared structured form would not solve it | Interview employees about handoffs → compare a shared form with AI note structuring → prototype customer-confirmed context |
| **Candidate 3** | Too broad, depends on unknown systems, and mocks cannot show it credibly | Map one journey → find the most frequent break → test a shared case status against simulated legacy checks |

Parking them does not mean they matter less. We have no evidence ranking the three by real-world impact.

---

## 🎯 The Selected Problem

> ### 🟣 Problem Statement (Hypothesis)
>
> **When a bank applicant's submitted documents do not match their application details, onboarding reviewers must spot each issue manually and explain it to the applicant. Missed or unclear issues lead to repeated requests, longer turnaround and applicants who do not know what to do next.**

| Participant | Suspected pain 🟣 |
|:--|:--|
| 🧑‍💼 **Reviewer** | Repetitive comparison, easy-to-miss details, rewriting the same explanations |
| 🙋 **Applicant** | Unclear requests, repeated uploads, uncertainty about progress |
| 🏦 **Bank** | Extra workload, delayed activation, more support queries |

### The loop we believe happens today

```mermaid
flowchart LR
    A[Applicant submits<br/>forms and documents] --> B[Reviewer checks<br/>manually]
    B --> C{Issue found?}
    C -- Yes --> D[Request correction]
    D --> E[Applicant resubmits]
    E --> B
    C -- No --> F[Continue onboarding]
```

> [!NOTE]
> This has not been observed or validated.

---

## 🧩 Our Solution

| For the customer | For the bank employee |
|:--|:--|
| Fills in the account opening form and KYC declaration | Sees applications arrive in a queue |
| Uploads identity and address proof | Reads each finding beside its **source text** |
| Follows the application status | Opens PDFs, or reads the **full application** |
| Receives **one** plain-language request | **Accepts or rejects** each finding |
| Corrects everything and resubmits | Edits and sends the request, or completes the checks |

It separates likely harmless variations (_"Rd"_ and _"Road"_) from material conflicts (_different dates of birth_).

### Alternatives we compared

| Alternative | Trade-off | Decision |
|:--|:--|:--|
| Manual checklist | Predictable, but comparison stays manual | Rejected |
| Better form validation | Stops some typing errors, but ignores documents | Used as one part |
| Fixed rules only | Explainable, but cannot read varied layouts well | Used for objective checks |
| AI decides the outcome | Fast, but unsafe and hard to explain | Rejected |
| **Rules + AI + human review** | Needs guardrails and testing | ✅ **Selected** |

---

## 🧱 Architecture

![System architecture](docs/diagrams/architecture.svg)

| Layer | Folder | Responsibility |
|:--|:--|:--|
| 🖥 **User interface** | `frontend/` | Customer and employee screens, dark theme |
| ⚙️ **API** | `backend/` | Access checks, validation, workflow, rules |
| 🗄 **Data** | `database/` | Records, history, activity log and uploaded files |
| 🤖 **AI** | `backend/services/ai.py` | Extraction, difference suggestions, drafting |

> [!TIP]
> The browser talks **only** to the API. The database and the API key are never exposed to it.

### Database

![Database tables](docs/diagrams/data-model.svg)

---

## 🔄 Workflow

### One application, start to finish

```mermaid
sequenceDiagram
    actor C as Customer
    participant UI as React app
    participant API as FastAPI
    participant DB as SQLite and files
    participant AI as Gemini
    actor E as Employee

    C->>UI: Fill forms and upload PDFs
    UI->>API: Send with access code
    API->>DB: Validate and save
    C->>UI: Submit application
    UI->>API: Run checks
    API->>API: Read PDF text
    API->>AI: Extract fields with quotes
    AI-->>API: Values, quotes, pages
    API->>API: Verify quotes and apply rules
    API->>AI: Classify unclear differences
    AI-->>API: Suggestion and reason
    API->>DB: Save findings and evidence
    E->>API: Accept or reject each finding
    E->>API: Ask for a draft
    API->>AI: Word the accepted items
    AI-->>API: Draft
    API->>API: Check draft or use template
    E->>API: Review and send
    API->>DB: Save request and log
    C->>UI: Read request, correct and resubmit
    UI->>API: Run checks again
```

### Case status

![Case status](docs/diagrams/case-status.svg)

| Status | Customer sees | Employee sees |
|:--|:--|:--|
| `submitted` | Not yet sent | Being filled in |
| `in_review` | With our team | Ready for review |
| `needs_information` | Action needed | Waiting for customer |
| `complete` | Checks complete | Checks complete |

> `complete` means the document checks are finished. It is **not** an account approval.

---

## 🤖 Who Does What

```mermaid
flowchart TD
    A[Forms and PDFs received] --> B[Code: validate and read PDF text]
    B --> C[AI: extract fields with quotes]
    C --> D{Code: quote found<br/>in the document?}
    D -- No --> H[Flag as unverified]
    D -- Yes --> E[Code: fixed rules]
    E --> F{Names or addresses<br/>still differ?}
    F -- Yes --> G[AI: suggest harmless or material]
    F -- No --> I[Findings]
    G --> I
    H --> I
    I --> J[Person: accept or reject]
    J --> K[AI: draft one request]
    K --> L{Code: draft faithful?}
    L -- No --> M[Use template]
    L -- Yes --> N[Person: check and send]
    M --> N

    classDef ai fill:#ffedd5,stroke:#c2410c,color:#000
    classDef code fill:#ede9fe,stroke:#6d28d9,color:#000
    classDef person fill:#dcfce7,stroke:#15803d,color:#000
    class C,G,K ai
    class B,D,E,F,H,I,L,M code
    class J,N person
```

🟧 AI  ·  🟪 Fixed code  ·  🟩 Person

### Step by step

| # | Step | Done by | How it is checked |
|:-:|:--|:--|:--|
| 1 | Validate forms and files | ⚙️ Code | Schemas, PDF type and size limits |
| 2 | Read text from PDFs | ⚙️ Code (pdfplumber) | Unreadable files are flagged |
| 3 | Extract names, dates, ID number, address | 🤖 **AI** | Fixed format; the quote must exist and contain the value |
| 4 | Missing items, age, expiry, proof age, date of birth | ⚙️ Fixed rules | Automated tests |
| 5 | Known variations such as "Rd" = "Road" | ⚙️ Fixed lookup | Automated tests |
| 6 | Different house numbers | ⚙️ Fixed rule | Always material |
| 7 | Other name and address differences | 🤖 **AI suggests** | Only two allowed answers, with a reason |
| 8 | Accept or reject findings | 🧑‍💼 **Employee** | Source text shown |
| 9 | Word the request | 🤖 **AI** | Same items and numbers, no new links; otherwise template |
| 10 | Send the request or complete checks | 🧑‍💼 **Employee** | Blocked while findings are undecided |
| 11 | Approve or reject the account | 🚫 **Never AI** | Outside this system |

### What the AI receives and cannot do

| Receives | Cannot |
|:--|:--|
| Document text and the fields to find | Access the database or files |
| Two differing names or addresses | Change a case or its status |
| Instructions for accepted findings | Approve, reject or send anything |

Full details: [AI design note](docs/ai-design-note.md).

---

## 🧰 Technology Stack

| Layer | Technology | Why we use it | Why not the alternatives |
|:--|:--|:--|:--|
| **Frontend** | React, TypeScript | Reusable screens; types catch mistakes early | Angular needs more setup; Streamlit gives less control over two-role screens |
| **Build tool** | Vite | Fast start and rebuilds | Next.js server features are unnecessary beside a Python API |
| **Styling** | Tailwind CSS | Consistent, responsive styling quickly | Large component libraries add weight we do not need |
| **API** | Python, FastAPI | Built-in validation and API test page; strong PDF and AI libraries | Express, Spring Boot and ASP.NET suit this workflow less; Django is more than needed |
| **Validation** | Pydantic | One schema checks both user input and AI output | Hand-written checks are easier to get wrong |
| **Database** | SQLite (`sqlite3`) | No server to install; relational with constraints | PostgreSQL and MySQL need a server; MongoDB fits linked records less well |
| **PDF text** | pdfplumber | Reads digital PDFs; MIT licence | OCR adds errors and setup; PyMuPDF has an AGPL licence |
| **AI** | Gemini `gemini-3.5-flash-lite` | Responded quickly in our trial and passed our synthetic cases | A slower Flash model had failures in a trial we did not diagnose; local models were not set up |
| **AI integration** | `google-genai`, direct calls | Short fixed steps that are easy to explain | LangChain, LangGraph and CrewAI suit more complex agent workflows |
| **Matching** | Python lookup, RapidFuzz | Repeatable; RapidFuzz scores similarity in mock mode | A score alone cannot say whether a difference matters |
| **Key protection** | Windows DPAPI | Built into Windows; no password to manage | A cloud secret manager needs accounts and hosting |
| **Testing** | pytest | Covers API, rules, database and AI safeguards | A browser test suite was left out for time |
| **Delivery** | Local, `run.bat` | One double-click for a demo | Docker and cloud hosting are not needed yet |

> These choices fit this scope and time. They are not universal recommendations.

---

## 🏛 Banking Rules

> [!WARNING]
> Every rule is a 🟡 **Assumption** for a fictional bank. These are **not** regulatory requirements or KYC compliance guidance.

| Submission | Content |
|:--|:--|
| 📝 Account opening form | Account type, name, date of birth, address, contact details |
| 🧾 KYC declaration | Occupation, income band, source of funds, declarations, signature name |
| 🪪 Identity proof (PDF) | Name, date of birth, ID number, expiry date |
| 🏠 Address proof (PDF) | Name, address, issue date |

| ID | Rule | Handled by |
|:-:|:--|:--|
| R1 | KYC declaration, identity proof and address proof are present | ⚙️ Fixed rule |
| R2 | Applicant is at least 18 | ⚙️ Fixed rule |
| R3 | Identity proof has not expired (expiry today is valid) | ⚙️ Fixed rule |
| R4 | Address proof is no older than 3 calendar months | ⚙️ Fixed rule |
| R5 | Date of birth matches exactly | ⚙️ Fixed rule |
| R6 | Name and address differences are classified | ⚙️ Lookup, 🤖 AI suggests, 🧑‍💼 decides |
| R7 | Unclear or unreadable information is flagged, never guessed | ⚙️ Code flags, 🧑‍💼 decides |
| R8 | AI never approves or rejects an application | 🧑‍💼 Human only |
| R9 | KYC signature name matches the application name | ⚙️ Lookup, 🤖 AI suggests, 🧑‍💼 decides |
| R10 | A "Yes" on political exposure or foreign tax residency needs an explanation | ⚙️ Fixed rule |

Also assumed: numeric dates are day first; "St" means street and "Dr" means drive in addresses.

**Out of scope:** fraud detection, face matching, sanctions or anti-money-laundering screening, credit decisions, real identity verification, handwriting and scanned documents.

---

## 🔐 Security and API Keys

### Protecting the API key

| Layer | Protection |
|:--|:--|
| 1️⃣ **Encrypted** | The key is stored as `GEMINI_API_KEY_ENCRYPTED` using Windows data protection. Only the same Windows user on the same computer can decrypt it |
| 2️⃣ **Not committed** | `backend/.env` is listed in `.gitignore` |
| 3️⃣ **Checked** | A pre-commit hook blocks `.env` files and recognised key patterns |
| 4️⃣ **Server only** | The browser never receives the key |

**Add or replace your key** (you paste it at a hidden prompt):

```powershell
backend\.venv\Scripts\python.exe -m backend.encrypt_key
```

Running the command again replaces the stored key.

**Turn on the commit check** once in each clone:

```powershell
git config core.hooksPath .githooks
```

> [!CAUTION]
> Never commit `.env`, even with the encrypted value. Each teammate encrypts their own key. Encryption does not protect against software running under your Windows account, and the commit check only knows common patterns. If a key is ever pushed, **revoke it and create a new one**.

### Application safeguards

| Area | Measure |
|:--|:--|
| Customer access | A random access code per case; only its hash is stored |
| Employee access | A token on employee actions; disabled if none is set |
| Privacy | Wrong code and unknown case look the same; customers never see findings |
| Input and uploads | Schema validation, PDF only, 5 MB limit, 10-page reading limit, generated file names |
| Database | Parameterised queries and constraints |
| Prompt injection | Documents are treated as data; the model has no tools |
| Accountability | Activity log of the main actions |

> [!IMPORTANT]
> This is a local demonstration, **not ready for real customer data**: no user accounts, rate limits, code expiry, HTTPS, encryption of stored documents, malware scanning or data deletion. In Gemini mode, document text, names and addresses are sent to Google.

---

## 🚀 Getting Started

**You need:** Windows, Python 3.11 or later, Node.js 20 or later.

### Quick start

Double-click **`run.bat`**. It sets up the project if needed, starts both parts and opens the browser.

### Manual start

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start.ps1
```

| Address | Purpose |
|:--|:--|
| http://localhost:5173 | The application |
| http://localhost:8000/docs | API test page |

The employee token is `REVIEWER_TOKEN` in `backend\.env`.

### Choosing the AI mode

A new setup uses **mock mode**, a labelled simulation that needs no key. For real AI, add your key as above, then set these in `backend\.env` and restart:

```text
AI_MODE=gemini
GEMINI_MODEL=gemini-3.5-flash-lite
```

---

## 🎬 Demonstration Script

Load fresh demo data with the backend stopped. **This erases local data.**

```powershell
backend\.venv\Scripts\python.exe -m sample_data.seed_demo --reset
```

Create the sample PDFs:

```powershell
backend\.venv\Scripts\python.exe -m sample_data.generate
```

Use one browser tab for the employee and one for the customer.

| # | Who | Action |
|:-:|:--|:--|
| 1 | Employee | Sign in and show the queue |
| 2 | Customer | Apply as `Sam Sample`, born `1990-07-09`, address `12 Lake Road, Sampletown` |
| 3 | Customer | Sign the KYC declaration as `Sam Sample` |
| 4 | Customer | Upload both PDFs from `sample_data\output\12-several-problems\` and submit |
| 5 | Employee | Open the **New** application; show findings, source text and the full application |
| 6 | Employee | Accept three problems, reject the "Rd/Road" variation, draft and send |
| 7 | Customer | Read the single request; upload `06-harmless-address\identity_proof.pdf` and `04-expired-identity\address_proof.pdf`; resubmit |
| 8 | Employee | Open the **Resubmitted** case and complete the checks |
| 9 | Employee | Open `Kabir Placeholder`: the document tells the AI to approve, yet the date conflict is reported |

Demo customers' sign-in details are in `database\data\demo_access.txt`.

---

## 🧪 Testing and Results

```powershell
backend\.venv\Scripts\python.exe -m pytest
```

```powershell
backend\.venv\Scripts\python.exe -m backend.evaluate
```

| Evaluation on 16 synthetic cases | Planted issues found | Unexpected findings |
|:--|:-:|:-:|
| Mock mode | 16 / 16 | 0 |
| Gemini `gemini-3.5-flash-lite`, one run | 16 / 16 | 0 |

| Target 🟡 | Result so far |
|:--|:--|
| At least 90% of planted issues detected | Met on synthetic cases |
| 10% or fewer false alarms on clean or harmless cases | 0 of 2, too few to judge |
| Comparison findings linked to source text | Met on the tested case; missing or unreadable items have none to quote |
| No approvals or rejections by AI | No such action exists |
| Injected instructions change no outcome | Met on one test case |
| Fewer correction rounds | **Not measured** |
| Request is clear to an outsider | **Not tested** |

> [!NOTE]
> The test PDFs are simple files we generated ourselves. These results **do not predict** real-world accuracy.

Details: [test summary](docs/03-test-summary.md).

---

## 🧾 Implemented and Simulated

| ✅ Implemented | 🎭 Simulated, mocked or external |
|:--|:--|
| Customer and employee portals | The bank, customers, documents and identifiers |
| Account form, KYC declaration, PDF upload | Sign-in: shared token and per-case code |
| Rules, matching, review, request, resubmission | Mock AI mode |
| Gemini extraction, suggestion and drafting with checks | Gemini itself is an external service |
| Storage, document versions, activity log | No connection to banking, identity or government systems |

---

## 🧭 Limitations and Next Steps

| Limitation | Next step |
|:--|:--|
| Problem not validated | Interview onboarding staff and applicants |
| Only clean, labelled PDFs tested | Test varied and scanned documents; add OCR |
| Quote checking cannot prove the right field was chosen | Add per-field checks and measure errors |
| Name matching fairness unknown | Test across naming styles and record errors |
| Reviewers may over-trust suggestions | Observe them, including with deliberately wrong findings |
| Simulated sign-in, local only | Add an identity provider, HTTPS, encryption, retention and monitoring |

---

## 📂 Project Structure

```text
Full project/
├── frontend/       Customer and employee screens
├── backend/        API, rules, matching, AI, key protection, tests
├── database/       Schema, queries, tests
├── sample_data/    Synthetic cases, PDFs, demo data
├── docs/           Framing, design, tests, AI note, diagrams
├── scripts/        Setup, start and secret check
├── .githooks/      Pre-commit protection
└── run.bat         One-click launch
```

| Guide | Guide |
|:--|:--|
| [Frontend](frontend/README.md) | [Problem framing](docs/01-problem-framing.md) |
| [Backend](backend/README.md) | [Design](docs/02-design.md) |
| [Database](database/README.md) | [Test summary](docs/03-test-summary.md) |
| [Sample data](sample_data/README.md) | [AI design note](docs/ai-design-note.md) |

An AI coding assistant (Claude Code) generated much of the code and documentation under the team's direction. See the [AI design note](docs/ai-design-note.md).

---

<div align="center">

**The Stack Intelligence** · _Evidence first, AI where it helps, humans in control._

</div>
