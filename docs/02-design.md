# Stage 2: Design

## Journey

![Application journey](diagrams/customer-journey.svg)

## Architecture

![System architecture](diagrams/architecture.svg)

![Case status](diagrams/case-status.svg)

![Database](diagrams/data-model.svg)

## Alternatives considered

| Approach | Trade-off | Outcome |
|---|---|---|
| Manual checklist | Predictable, but comparison stays manual | Rejected |
| Better form validation only | Prevents typing errors; does not check documents | Partly used |
| Fixed rules only | Explainable; cannot read varied layouts well | Used for objective checks |
| AI decides outcomes | Fast, but unsafe and hard to explain | Rejected |
| Rules, AI and human review | Needs guardrails and evaluation | Selected |

## Key decisions

| Area | Decision | Reason |
|---|---|---|
| Product | One request after all findings are decided | Avoids drip-feeding corrections |
| Process | A person decides every finding and sends every message | Accountability |
| Data | Keep versions, rounds and an audit log | Traceability |
| Technical | Rules and database are independent of the AI provider | Mock mode and testing |
| Security | Customer sees only their case and sent requests | Least exposure |
| Operation | AI failure becomes a visible finding | A failure must not look like a clean case |

## Who does what

| Task | Handled by |
|---|---|
| Presence, age, expiry, age of proof, date of birth | Fixed rules |
| Capitals, spacing, honorifics, abbreviations | Fixed lookup |
| Reading fields from documents | AI, verified by code |
| Remaining name and address differences | AI suggests, employee decides |
| Wording the request | AI, verified by code, template fallback |
| Approving or rejecting an application | Outside the system; never AI |

## AI design

See the [AI design note](ai-design-note.md).

## Test approach

Synthetic cases with planted issues; automated tests for rules, API, access, invalid
input and database; deliberately wrong AI output; injected instructions; an evaluation
script run in mock and Gemini modes; browser walkthrough on desktop and phone widths.

## In a real organisation (not built)

Identity provider and roles, managed database and encrypted file storage, malware
scanning and OCR, background job queue, rate limits, retention and deletion policy,
monitoring of AI errors and reviewer overrides, and compliance review of every rule.
