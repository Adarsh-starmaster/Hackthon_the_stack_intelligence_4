"""Builds the single correction request from accepted findings only."""

import re

from backend.services.ai import AIError


def _compose(name, texts):
    lines = "\n".join(f"{i}. {text}" for i, text in enumerate(texts, start=1))
    return (
        f"Hello {name},\n\n"
        "To continue your application, please sort out the following:\n\n"
        f"{lines}\n\n"
        "Send all corrections together, then submit your application again.\n\n"
        "Example Bank (fictional)"
    )


def _is_faithful(items, findings):
    """One line per accepted finding, with no new numbers or links."""
    expected = {f["finding_id"]: f["applicant_text"] for f in findings}
    if sorted(i.finding_id for i in items) != sorted(expected):
        return False
    for item in items:
        source = expected[item.finding_id]
        if set(re.findall(r"\d+", item.text)) != set(re.findall(r"\d+", source)):
            return False
        if re.search(r"https?://|www\.|\S+@\S+", item.text) and item.text != source:
            return False
    return True


def draft_request(applicant_name, findings, ai):
    """Return (message, drafted_by). Falls back to the template if AI output fails."""
    template = _compose(applicant_name, [f["applicant_text"] for f in findings])
    if ai.mode == "mock":
        return template, "template"
    try:
        items = ai.draft(findings)
    except AIError:
        return template, "template"
    if not _is_faithful(items, findings):
        return template, "template"
    by_id = {i.finding_id: " ".join(i.text.split()) for i in items}
    return _compose(applicant_name, [by_id[f["finding_id"]] for f in findings]), "ai"
