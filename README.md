<div align="center">

# 🏦 The Stack Intelligence

### Customer Onboarding Hackathon · Banking Sector

**One clear request instead of several rounds of back-and-forth.**

`Stage 1: Discover and Frame` · `Retail Banking` · `KYC & Account Opening` · `Synthetic Data Only`

</div>

---

## 📑 Contents

1. [Team](#-team)
2. [At a Glance](#-at-a-glance)
3. [How to Read the Evidence Labels](#-how-to-read-the-evidence-labels)
4. [Challenge Context](#-challenge-context)
5. [Candidate Problem Shortlist](#-candidate-problem-shortlist)
6. [Selected Problem](#-selected-problem)
7. [Why We Selected It](#-why-we-selected-it)
8. [Banking Assumptions and Rules](#-banking-assumptions-and-rules)
9. [What Success Looks Like](#-what-success-looks-like)
10. [What Remains Uncertain](#-what-remains-uncertain)
11. [Parked Problems and Next Steps](#%EF%B8%8F-parked-problems-and-next-steps)
12. [Solution Summary](#-solution-summary)
13. [Project Status](#-project-status)
14. [Rules vs. AI: Division of Responsibility](#️-rules-vs-ai-division-of-responsibility)
15. [Technology Stack](#-technology-stack)
16. [System Architecture and Application Journey](#️-system-architecture-and-application-journey)
17. [Data Storage and Auditability](#️-data-storage-and-auditability)

---

## 👥 Team

**Team name:** The Stack Intelligence

| # | Name | Role No|
|:-:|:--|:--|
| 1 | Aarav Nautiyal | 123102076 | 
| 2 | Rachit | 123110012 | 
| 3 | Nancy Bansal | 123109052 | 
| 4 | Adarsh Singh | 123102010 | 

---

## ⚡ At a Glance

| | |
|:--|:--|
| **Sector** | Retail banking (fictional bank) |
| **Journey** | Opening an account for an individual customer, including KYC document checks |
| **Selected problem** | Document mismatches that cause repeated correction requests |
| **Who is affected** | Onboarding reviewers and applicants |
| **AI's role** | Extracts, compares, explains and drafts. It **recommends only**. |
| **Human's role** | A reviewer accepts or rejects every finding |
| **Parked** | Assisted-to-digital context loss · Fragmented channels and legacy checks |

---

## 🏷 How to Read the Evidence Labels

| Label | Meaning |
|:--|:--|
| 🔵 **Given** | Information supplied in the challenge brief |
| 🟢 **Researched** | Information supported by a source our team has found |
| 🟡 **Assumption** | A reasonable condition we have chosen for this exercise |
| 🟣 **Hypothesis** | Something we believe may be true but still need to validate |

> [!IMPORTANT]
> We have **no Researched evidence yet**. Our problem claims are hypotheses, and we present them as such.

---

## 🧭 Challenge Context

| Statement | Label |
|:--|:-:|
| A fictional organisation offers services to individual customers. | 🔵 Given |
| Onboarding may begin on a website or with help from an employee. | 🔵 Given |
| Customers may provide supporting information or documents, which may be reviewed. | 🔵 Given |
| A customer receives an outcome or a request for further action. | 🔵 Given |
| The sector, regulations, systems and business rules are unspecified. | 🔵 Given |
| The organisation is a retail bank opening accounts for individuals. | 🟡 Assumption |

---

## 🔍 Candidate Problem Shortlist

### Candidate 1 · The Document Correction Loop ✅ _Selected_

| | |
|:--|:--|
| **Problem** | When submitted documents do not match application details, reviewers must spot each issue manually and explain it to the applicant. |
| **Who experiences it** | Reviewers and applicants |
| **Why it may matter** 🟣 | Missed or unclear issues may lead to repeated requests, longer turnaround and applicants who do not know what to do next. |
| **What supports our view** | 🔵 The brief's journey includes document submission, review and requests for further action. This shows the step exists, **not** that the problem is frequent. |
| **Assumed** 🟡 | Applications need a form, identity proof and address proof. Reviewers compare them by hand. |
| **Unknown** | How often mismatches occur, how many correction rounds follow and how long each takes |

### Candidate 2 · Lost Context Between Assisted and Digital Onboarding ⏸ _Parked_

> _"How might we ensure a seamless transition between employee-assisted and digital customer onboarding so that customers don't have to repeatedly provide information or explain their requirements?"_

| | |
|:--|:--|
| **Problem** | A customer starts with an employee (by phone or in person), switches online, and the context does not carry over. |
| **Who experiences it** | Applicants and onboarding employees |
| **Why it may matter** 🟣 | Customers may repeat information or restart steps, and important details may be lost. |
| **What supports our view** | 🔵 The brief says onboarding may start digitally or with an employee. It does **not** say context is lost between them. |
| **Assumed** 🟡 | Employees record conversation notes, and customers continue online afterwards. |
| **Unknown** | How often customers switch channels and what information is actually lost |
| **Candidate response** | _OnboardSync_: AI structures employee notes, flags uncertain details and lets the customer confirm them online. |

### Candidate 3 · Fragmented Channels and Legacy Checks ⏸ _Parked_

| | |
|:--|:--|
| **Problem** | Channel intake, document records and legacy core checks are disconnected or joined by ad-hoc workarounds, so teams piece context together manually. |
| **Who experiences it** | Reviewers, assisted agents, integration engineers and applicants |
| **Why it may matter** 🟣 | Broken handoffs and inconsistent status checks may cause duplicate requests, slower turnaround and delivery that struggles beyond demos. |
| **What supports our view** | 🔵 The brief says the journey may involve several teams, systems and parties. It does **not** describe them as fragmented. |
| **Assumed** 🟡 | Several systems hold parts of one application. Legacy checks can be simulated. |
| **Unknown** | The real system landscape, integration limits and where handoffs fail |

---

## 🎯 Selected Problem

> ### 🟣 Problem Statement (Hypothesis)
>
> **When a bank applicant's submitted documents do not match their application details, onboarding reviewers must spot each issue manually and explain it to the applicant. Missed or unclear issues lead to repeated requests, longer turnaround and applicants who do not know what to do next.**

### Who is affected

| Participant | Suspected pain 🟣 |
|:--|:--|
| 🧑‍💼 **Onboarding reviewer** | Repetitive comparison, easy-to-miss details and rewriting the same explanations |
| 🙋 **Applicant** | Unclear requests, repeated resubmission and uncertainty about progress |
| 🏦 **Bank** (indirect) | Extra workload, delayed account activation and more support queries |

### The suspected loop

```mermaid
flowchart LR
    A[Applicant submits<br/>form and documents] --> B[Reviewer checks<br/>manually]
    B --> C{Issue found?}
    C -- Yes --> D[Request correction]
    D --> E[Applicant resubmits]
    E --> B
    C -- No --> F[Continue onboarding]
```

> [!NOTE]
> This diagram shows what we **believe** happens. It has not been observed or validated.

---

## 💡 Why We Selected It

| Criterion | Candidate 1 ✅ | Candidate 2 | Candidate 3 |
|:--|:--|:--|:--|
| **Clear users** | Reviewer and applicant | Applicant and employee | Many groups, broad focus |
| **Fit for AI** | Extraction, comparison and drafting | Mainly structuring notes | Less clear; much is integration work |
| **Fixed rules vs AI** | Clear boundary | Clear but narrow | Depends on unknown systems |
| **Testable in the time available** | Known issues can be planted in synthetic cases | Captured facts can be checked | Hard to test realistically with mocks |
| **Main risk** | Document extraction takes too long | Seen as form pre-filling | Scope too large |

_These comparisons are team judgements, not measured results._

**Our reasoning**

- ✔️ It is a **focused slice** of the journey with a visible before and after.
- ✔️ AI has a **useful but limited role**, while important rules stay deterministic.
- ✔️ It can be **tested** against synthetic cases with known correct answers.
- ✔️ It connects **document verification** with **applicant communication**.
- ⚠️ Document checking is a common idea, so our focus is the full **resolution loop**: evidence, reviewer decision, one clear request, resubmission and recheck.

---

## 🏛 Banking Assumptions and Rules

> [!WARNING]
> Everything in this section is a 🟡 **Assumption** for a fictional bank. These are **not** real regulatory requirements and must not be treated as KYC compliance guidance.

### Required submissions

| Item | Assumed content |
|:--|:--|
| 📝 Application form | Name, date of birth, address and contact details |
| 🪪 Identity proof | Name, date of birth, ID number and expiry date |
| 🏠 Address proof | Name, address and issue date |

### Assumed checks

| ID | Rule | Handled by |
|:-:|:--|:--|
| R1 | All three submissions must be present | ⚙️ Fixed rule |
| R2 | Applicant must be at least 18 years old | ⚙️ Fixed rule |
| R3 | Identity proof must not be expired | ⚙️ Fixed rule |
| R4 | Address proof must be issued within the last 3 months | ⚙️ Fixed rule |
| R5 | Date of birth must match exactly across form and identity proof | ⚙️ Fixed rule |
| R6 | Differences in name or address are classed as likely harmless or material | 🤖 AI suggests, 🧑‍💼 reviewer decides |
| R7 | Unclear or unreadable information is flagged, never guessed | 🤖 AI flags, 🧑‍💼 reviewer decides |
| R8 | No application is approved or rejected by AI | 🧑‍💼 Human only |

### Constraints

- Only **synthetic** customers, documents and identifiers are used.
- Document content is treated as **untrusted input**, never as instructions to the AI.
- No connection to real banking, identity or government systems.

### Out of scope

Fraud detection · Face matching · Sanctions or anti-money-laundering screening · Credit decisions · Real identity verification · Handwriting recognition

---

## 📈 What Success Looks Like

**Intended outcome:** an applicant receives **one complete, understandable request**, and a reviewer can check every finding against its source.

| Measure | Proposed target 🟡 |
|:--|:--|
| Planted issues detected | At least 90% |
| False alarms on clean or harmless cases | 10% or fewer |
| Findings linked to source text | 100% |
| Applications approved or rejected by AI | Zero |
| Injected instructions changing an outcome | Zero |
| Correction rounds per case | Fewer than a one-issue-at-a-time baseline |
| Request clarity | A person outside the build team can state what to fix |

> [!NOTE]
> These are targets, **not results**. A small synthetic test set cannot prove real-world impact, and the baseline comparison is a simulation.

---

## ❓ What Remains Uncertain

| Open question | How we would validate it |
|:--|:--|
| How common are document mismatches? | Find published sources; review anonymised case data with permission |
| How many correction rounds occur? | Interview onboarding staff; measure case histories |
| Are unclear requests a major cause of repeats? | Interview applicants and reviewers |
| Will reviewers trust and check AI findings, or accept them blindly? | Observe reviewers using the prototype, including with deliberately wrong findings |
| Can AI separate harmless variations from real conflicts reliably and fairly? | Test varied name and address formats and record errors by type |
| Will extraction work on lower-quality documents? | Test beyond clean samples in a later iteration |

---

## ⏸️ Parked Problems and Next Steps

| Parked problem | Why we parked it | What we would do next |
|:--|:--|:--|
| **Candidate 2:** Assisted-to-digital context loss | AI role is narrower, and we must first show why a shared structured form would not solve it | 1. Interview employees about what is lost at handoff<br/>2. Compare a shared form with AI note structuring<br/>3. Prototype source-linked, customer-confirmed context |
| **Candidate 3:** Fragmented channels and legacy checks | Scope is broad, depends on unknown systems and is hard to demonstrate credibly with mocks | 1. Map one journey and its handoffs<br/>2. Identify the most frequent break<br/>3. Test a shared case status against simulated legacy checks |

---

## 🧩 Solution Summary

> [!NOTE]
> This is our **initial direction**. Alternatives and design decisions will be settled in Stage 2.

```mermaid
flowchart LR
    A[Submit form<br/>and documents] --> B[Extract details]
    B --> C[Apply fixed rules<br/>and AI comparison]
    C --> D[Reviewer accepts or<br/>rejects each finding]
    D --> E[One plain-language<br/>request and status]
    E --> F[Resubmit and recheck]
    F --> B
```

1. An applicant submits a form and synthetic documents containing a few problems.
2. The system finds missing items and mismatches, showing the **source text** behind each finding.
3. It separates likely harmless variations (_"Rd"_ and _"Road"_) from material conflicts (_different dates of birth_).
4. A reviewer **accepts or rejects** each finding.
5. The applicant receives one plain-language request and can see their status.

### Alternatives to compare in Stage 2

| Alternative | Trade-off to examine |
|:--|:--|
| Manual checklist | Simple and predictable, but comparison stays manual |
| Fixed rules only | Explainable, but may struggle with natural variations |
| Better form validation | Prevents some input errors, but does not check documents |
| Rules + AI + human review _(current preference)_ | Handles variation, but needs evaluation and guardrails |

---

## 🚧 Project Status

| Area | Status |
|:--|:--|
| Problem discovery and framing | 📄 Documented in this README |
| Design | ⬜ Not started |
| Prototype | ⬜ Not started |
| Testing | ⬜ Not started |

<details>
<summary><b>Sections to complete as the project progresses</b></summary>

<br/>

| README section | Current position |
|:--|:--|
| **Technology stack** | To be selected in Stage 2. Must include a user interface, service/API layer, data store and AI component. |
| **Setup instructions** | To be added with the first working slice |
| **Implemented components** | None yet |
| **Simulated components** | Planned: bank systems, customer data and documents |
| **Known limitations** | Evidence is unvalidated; scope covers synthetic, clearly formatted documents only |
| **Test instructions** | To be added with tests, including incorrect output, ambiguous input, prompt injection and out-of-path cases |
| **AI design note** | To cover model, prompts, context, guardrails, evaluation and failure modes |

</details>

---

<div align="center">

**The Stack Intelligence** · _Evidence first, AI where it helps, humans in control._

</div>

---

## ⚖️ Rules vs. AI: Division of Responsibility

The system uses deterministic rules for objective checks and AI for interpreting unstructured information. Final application decisions always remain with the human reviewer.

| Task | Handled By |
|---|---|
| Missing documents, age, expiry, address proof age, and date-of-birth matching | Fixed rules |
| Known variations (e.g., Rd = Road, capitalization, spacing) | Fixed lookup |
| Extracting fields from documents | AI |
| Remaining name and address differences | AI suggests; reviewer decides |
| Drafting information requests | AI, using accepted findings only, with a template fallback |
| Approving or rejecting applications | Human reviewer only |

### 🛡️ AI Guardrails

- **Evidence-backed extraction:** Every AI-generated value must include a source quote that appears in the original document. Unsupported values are flagged.
- **Fixed output schema:** AI responses must conform to a predefined schema and undergo validation.
- **Untrusted document content:** Document text is treated strictly as data, never as instructions to the model.
- **No autonomous actions:** The AI cannot approve, reject, or independently take actions on applications.
- **Controlled drafting:** Generated requests must cover every accepted finding and contain no unrelated claims.
- **Human oversight:** All proposed differences and decisions remain subject to reviewer verification.

---
## Database setup

The project uses local SQLite storage.

### Requirements

- Python 3.11 or newer
- Virtual environment recommended

### Install Python dependencies

```bash
python -m pip install -r requirements.txt
## 🧰 Technology Stack

The architecture prioritizes rapid development, explainability, deterministic processing, and reliable human oversight.

| Layer | Technology | Rationale |
|---|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS | Provides a responsive, component-based interface for applicant and reviewer workflows without unnecessary server-side complexity. |
| API | Python, FastAPI | Offers lightweight API development and strong integration with document-processing and AI libraries. |
| Database | SQLite, SQLModel | Provides relational data management and an audit trail without requiring a separate database server. |
| PDF Processing | pdfplumber | Extracts text from digital PDFs without introducing unnecessary OCR errors. |
| AI | Gemini Flash-tier model (`google-genai`) + labelled mock | Enables fast document interpretation while supporting development and demonstrations without requiring live AI calls. |
| AI Framework | Direct SDK calls, Pydantic validation | Keeps the AI pipeline explicit, predictable, and schema-constrained without unnecessary agent frameworks. |
| Matching | Python normalization, RapidFuzz | Handles known text variations and similarity comparisons deterministically before involving AI. |
| Access Control | Simulated applicant and reviewer tokens | Demonstrates role-based access and API-level authorization without extensive identity-provider setup. |
| Testing | pytest, optional Playwright | Supports backend validation and an end-to-end user journey. |
| Delivery | Local demonstration | Keeps deployment simple and focused on demonstrating the core workflow. |

### Technology Selection Rationale

The selected technologies balance implementation speed, maintainability, and the requirements of the challenge.

- **Frontend:** Next.js and Angular introduce additional complexity or setup overhead. Streamlit offers less control over a responsive, two-role interface.
- **API:** FastAPI provides a lightweight Python-native backend. Django, Spring Boot, ASP.NET, Express, and NestJS were considered but offer less advantage for this particular document-processing workflow.
- **Database:** SQLite avoids external database infrastructure while retaining relational structure and auditability. MongoDB is less suitable for linked cases, findings, and reviewer decisions.
- **PDF Processing:** OCR is excluded from the initial implementation because Tesseract is not available in the current environment. Scanned PDFs are therefore a documented limitation. PyMuPDF was considered, but its AGPL licensing implications make pdfplumber a simpler choice here.
- **AI:** Gemini Flash-tier models offer a practical balance of speed and capability. Local inference through Ollama would introduce additional setup and performance constraints.
- **AI Framework:** Direct SDK integration avoids unnecessary abstraction. LangChain, LangGraph, and CrewAI are better suited to more complex agentic workflows.
- **Matching:** Deterministic normalization and RapidFuzz provide repeatable comparisons. Similarity scores alone are insufficient to determine whether a discrepancy is acceptable.
- **Access Control:** Simulated tokens demonstrate role separation without the setup overhead of Auth0, Keycloak, or Microsoft Entra ID.
- **Testing:** pytest covers core backend functionality, with Playwright reserved for a complete demonstration journey.
- **Delivery:** Local execution is sufficient for the demonstration; containerization and cloud deployment are outside the initial scope.

These choices are scope-dependent rather than universal technology recommendations. Teams with stronger experience in alternative stacks may reasonably choose differently.

---

---

## 🏗️ System Architecture and Application Journey

### System Architecture

The architecture keeps the browser-facing React screens separate from backend services. Applicant and reviewer screens communicate with the system through FastAPI, which coordinates document reading, deterministic rules and matching, database access, and AI-assisted processing.

![System Architecture](docs/images/kyc_system_architecture.png)

The React screens reach the database and AI only through FastAPI, keeping the API key on the server, and pytest covers the backend. The following diagram shows the process of one application from submission to resubmission.

### Application Journey

![Application Journey](docs/images/kyc_application_journey.png)

---

## 🗄️ Data Storage and Auditability

The system maintains structured records to ensure traceability across the application review lifecycle.

| Entity | Stored Information |
|---|---|
| Cases | Application and case details |
| Documents | Uploaded document metadata and references |
| Extracted Fields | Extracted value, supporting source quote, and page number |
| Findings | Detected discrepancies, associated rules, severity, and reviewer decision |
| Requests | Generated information requests and their contents |
| Audit Log | Chronological record of relevant system and reviewer actions |

### Data Integrity Principles

- Every extracted field should be traceable to its originating document.
- Findings retain their associated rule, severity, and decision.
- Reviewer actions are recorded for accountability.
- AI-generated suggestions remain distinguishable from verified information.
- Application approval and rejection remain exclusively human-controlled.
