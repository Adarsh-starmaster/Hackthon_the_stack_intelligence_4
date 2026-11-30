"""Rules, matching and AI guardrails. No network or real model is used."""

from datetime import date

import pytest

from backend.evaluate import check_case, reported
from backend.services.ai import AIError, DraftItem, ExtractedField, MockAI, verify_field
from backend.services.matching import compare, months_before, parse_date
from backend.services.messages import draft_request
from sample_data.cases import build_cases

CASES = {c["slug"]: c for c in build_cases()}


@pytest.mark.parametrize("slug", sorted(CASES))
def test_planted_issues_are_found_and_nothing_else(slug):
    result = check_case(CASES[slug], MockAI())
    assert reported(result) == [tuple(e) for e in CASES[slug]["expected"]]


def test_clean_case_has_no_findings():
    assert check_case(CASES["01-clean"], MockAI()).findings == []


def test_abbreviation_is_labelled_harmless_by_lookup():
    findings = check_case(CASES["06-harmless-address"], MockAI()).findings
    assert [(f["finding_type"], f["source"]) for f in findings] == [
        ("likely_harmless_variation", "lookup")
    ]


def test_every_comparison_finding_has_source_quotes():
    result = check_case(CASES["12-several-problems"], MockAI())
    known = {o["observation_id"]: o for o in result.observations}
    assert result.findings
    for finding in result.findings:
        assert finding["evidence"]
        assert all(known[e]["source_quote"] for e in finding["evidence"])


def test_matching():
    assert compare("address", "12 Lake Rd.", "12 lake road") == "known_variation"
    assert compare("address", "12 Lake Road", "21 Lake Road") == "number_conflict"
    assert compare("full_name", "Dr. Sam Sample", "Sam Sample") == "known_variation"
    assert compare("full_name", "Sam Sample", "Sam Simple") == "different"


def test_dates():
    assert parse_date("14/03/1998") == date(1998, 3, 14)
    assert parse_date("31 February 2026") is None
    assert months_before(date(2026, 5, 31), 3) == date(2026, 2, 28)


def field(value, quote, name="date_of_birth", page=1):
    return ExtractedField(field=name, value=value, quote=quote, page=page)


def test_quote_verification():
    pages = ["Date of birth: 14 May 1998"]
    assert verify_field(field("1998-05-14", pages[0]), pages)
    assert not verify_field(field("1998-03-14", pages[0]), pages)  # wrong value
    assert not verify_field(field("1998-03-14", "Date of birth: 14 March 1998"), pages)
    assert not verify_field(field("1998-05-14", pages[0], page=2), pages)


class InventingAI(MockAI):
    """A model that makes up a value matching the application."""

    def extract(self, document_type, pages):
        items = super().extract(document_type, pages)
        for item in items:
            if item.field == "date_of_birth":
                item.value = "1988-03-14"
        return items


def test_invented_ai_value_is_flagged_not_used():
    result = check_case(CASES["03-date-of-birth-conflict"], InventingAI())
    assert ("R7", "date_of_birth") in reported(result)
    assert any(not o["verified"] for o in result.observations)


class BrokenAI(MockAI):
    def extract(self, document_type, pages):
        raise AIError("Timeout")


def test_ai_failure_is_reported_instead_of_passing_the_case():
    result = check_case(CASES["01-clean"], BrokenAI())
    assert reported(result) == [("R7", "address_proof"), ("R7", "identity_proof")]


ACCEPTED = [{"finding_id": "F1", "applicant_text": "Your ID expired on 1 May 2026."}]


class DraftingAI(MockAI):
    mode = "gemini"

    def __init__(self, items):
        self.items = items

    def draft(self, findings):
        return self.items


def test_faithful_ai_draft_is_used():
    ai = DraftingAI([DraftItem(finding_id="F1", text="Your ID ran out on 1 May 2026.")])
    message, drafted_by = draft_request("Sam", ACCEPTED, ai)
    assert drafted_by == "ai" and "ran out" in message


@pytest.mark.parametrize("items", [
    [],  # misses a finding
    [DraftItem(finding_id="F2", text="Your ID expired on 1 May 2026.")],
    [DraftItem(finding_id="F1", text="Reply within 7 days. Expired 1 May 2026.")],
    [DraftItem(finding_id="F1", text="Expired 1 May 2026, see http://evil.example")],
])
def test_unfaithful_ai_draft_falls_back_to_template(items):
    message, drafted_by = draft_request("Sam", ACCEPTED, DraftingAI(items))
    assert drafted_by == "template"
    assert ACCEPTED[0]["applicant_text"] in message
