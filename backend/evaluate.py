"""Run every synthetic case through the checks and score the findings.

    python -m backend.evaluate

Uses AI_MODE from the environment. In mock mode this tests the rules and the
pipeline only; it says nothing about the quality of a real model.
"""

from backend.config import get_settings, load_env_file
from backend.services.ai import get_ai
from backend.services.documents import UnreadableDocument, read_pdf
from backend.services.rules import run_check
from backend.synthetic.cases import build_cases, make_pdf


def check_case(case, ai):
    documents = {}
    for document_type in ("identity_proof", "address_proof"):
        if case[document_type] is None:
            continue
        entry = {"document_id": document_type, "pages": [], "error": ""}
        try:
            entry["pages"] = read_pdf(make_pdf(case[document_type]))
        except UnreadableDocument as error:
            entry["error"] = str(error)
        documents[document_type] = entry
    return run_check(case["application"], documents, ai)


def reported(result):
    """Findings that ask for action. Likely harmless variations are excluded."""
    return sorted(
        (f["rule_id"], f["field_name"])
        for f in result.findings
        if f["finding_type"] != "likely_harmless_variation"
    )


def main():
    load_env_file()
    ai = get_ai(get_settings())
    planted = found = false_alarms = quiet_cases = noisy_quiet = 0
    print(f"AI mode: {ai.mode}\n")
    for case in build_cases():
        got = reported(check_case(case, ai))
        expected = [tuple(item) for item in case["expected"]]
        missed = [e for e in expected if e not in got]
        extra = [g for g in got if g not in expected]
        planted += len(expected)
        found += len(expected) - len(missed)
        false_alarms += len(extra)
        if not expected:
            quiet_cases += 1
            noisy_quiet += bool(extra)
        status = "PASS" if not missed and not extra else "FAIL"
        detail = "".join(
            f" {label}={items}" for label, items in (("missed", missed), ("extra", extra)) if items
        )
        print(f"{status}  {case['slug']}{detail}")
    print(f"\nPlanted issues detected: {found}/{planted}")
    print(f"Unexpected findings: {false_alarms}")
    print(f"Clean or harmless cases with a false alarm: {noisy_quiet}/{quiet_cases}")


if __name__ == "__main__":
    main()
