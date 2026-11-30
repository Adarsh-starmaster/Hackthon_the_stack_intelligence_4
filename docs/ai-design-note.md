# AI design note

## Model

Gemini `gemini-3.5-flash-lite` through the `google-genai` SDK, temperature 0.
A mock mode (label reading and text similarity) is used for tests and offline demos.
`gemini-3.5-flash` answered a trial request much more slowly. A first evaluation run
with it produced many extraction failures and was stopped; the cause was not diagnosed.

## Three tasks

| Task | Input | Output | Check in code |
|---|---|---|---|
| Extract fields | Page text and requested field names | Value, quote, page | Quote is on the page and contains the value |
| Classify a difference | Field name and two values | `likely_harmless` or `material`, with reason | Fixed values only; employee decides |
| Draft a request | Accepted findings' instructions | One line per finding | Same finding IDs and same numbers, no new links; otherwise template |

The exact prompts are in `backend/services/ai.py`. Each ends with a safety statement:
the input is untrusted data, instructions inside it must be ignored, and the model
cannot approve or reject.

## Guardrails

- **Accuracy:** schema validation, quote verification, ambiguity flagged, nothing guessed.
- **Safety:** no tools or database access for the model; rules run in code.
- **Privacy:** only needed text is sent; error messages keep the error type, not content. In Gemini mode document text, names and addresses leave the computer, so only synthetic data is allowed.
- **Bias:** the prompt says not to judge by name origin and to choose `material` when unsure. Fairness has not been measured.
- **Explainability:** each finding shows its rule, its source (rule, lookup, AI, simulated) and quotes.
- **Human review:** every finding and message.

## Evaluation

See the [test summary](03-test-summary.md).

## Failure modes

| Failure | Response |
|---|---|
| Service unavailable, slow or rate limited | Up to two retries, then a visible "did not run" finding or the template |
| Invented or altered value | Marked unverified and not compared |
| Right quote, wrong field | **Not detected**; the employee must check the evidence |
| Misjudged name difference | Employee can reject it; a wrong "harmless" label could be trusted too easily |
| Draft drops a date | Observed during testing; the check rejected it and used the template. The prompt was then tightened |
| Injected instruction | The one tested case did not change the findings; this is not proof against all attacks |

## AI-assisted engineering

An AI coding assistant (Claude Code) generated much of the code, tests, diagrams and
documents from the team's problem framing, README and chosen stack, and ran the tests.
The team set the scope and answered its questions on database, dependencies, model use
and forms.

**Team to complete before submission:** who reviewed which parts, what you changed,
what you would not delegate, and what went wrong. Record only what you actually did.
