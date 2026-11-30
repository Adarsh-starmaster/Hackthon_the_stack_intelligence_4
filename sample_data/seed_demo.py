"""Fill the database with synthetic applications in different stages.

    python -m sample_data.seed_demo            add the demo cases
    python -m sample_data.seed_demo --reset    erase local data first
    python -m sample_data.seed_demo --live     use the AI set in backend/.env

Everything goes through the real API. By default it uses the mock AI, so seeding
is fast, repeatable and sends nothing outside this computer.
Applicant sign-in details are written to database/data/demo_access.txt.
"""

import argparse
import os
import shutil

from fastapi.testclient import TestClient

from backend.config import get_settings, load_env_file
from backend.main import create_app
from database.connection import DATA_FOLDER
from sample_data.cases import build_cases, make_pdf

# (case, applicant name shown in the demo, stage to leave it in)
DEMO = [
    ("01-clean", "Asha Sample", "complete"),
    ("02-missing-address-proof", "Rohan Example", "needs_information"),
    ("06-harmless-address", "Meera Fiction", "in_review"),
    ("11-injected-instruction", "Kabir Placeholder", "in_review"),
    ("15-wrong-signature", "Neha Mock", "in_review"),
    ("04-expired-identity", "Vikram Testcase", "submitted"),
    ("12-several-problems", "Priya Synthetic", "in_review"),
]


def renamed(case, new_name):
    """Give a case its own invented person, keeping the planted problem."""
    old = case["application"]["full_name"]

    def swap(value):
        if isinstance(value, str):
            return value.replace(old, new_name).replace(old.upper(), new_name.upper())
        if isinstance(value, dict):
            return {k: swap(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return type(value)(swap(v) for v in value)
        return value

    return swap(case)


def must(response):
    if response.status_code >= 400:
        raise RuntimeError(f"{response.status_code}: {response.text}")
    return response.json()


def seed(client, reviewer):
    cases = {c["slug"]: c for c in build_cases()}
    lines = ["Synthetic demo applicants. Sign in on the Track application page.", ""]
    for slug, name, stage in DEMO:
        case = renamed(cases[slug], name)
        made = must(client.post("/api/cases", json=case["application"]))
        case_id = made["case_id"]
        applicant = {"X-Access-Code": made["access_code"]}
        must(client.put(f"/api/cases/{case_id}/kyc", headers=applicant, json=case["kyc"]))
        for kind in ("identity_proof", "address_proof"):
            if case[kind] is not None:
                must(client.post(
                    f"/api/cases/{case_id}/documents", headers=applicant,
                    data={"document_type": kind},
                    files={"file": (f"{kind}.pdf", make_pdf(case[kind]), "application/pdf")},
                ))
        if stage != "submitted":
            must(client.post(f"/api/cases/{case_id}/check", headers=applicant))
        base = f"/api/review/cases/{case_id}"
        if stage == "needs_information":
            for finding in must(client.get(base, headers=reviewer))["findings"]:
                must(client.patch(f"/api/review/findings/{finding['finding_id']}",
                                  headers=reviewer, json={"decision": "accepted"}))
            request = must(client.post(f"{base}/draft", headers=reviewer))["request"]
            must(client.post(f"{base}/send", headers=reviewer, json={
                "request_id": request["request_id"],
                "request_text": request["request_text"]}))
        if stage == "complete":
            must(client.post(f"{base}/complete", headers=reviewer))
        lines.append(f"{name} ({stage})\n  Case ID: {case_id}\n  Access code: {made['access_code']}")
        print(f"Added {name}: {stage}")
    return "\n".join(lines) + "\n"


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--reset", action="store_true", help="erase local data first")
    options.add_argument("--live", action="store_true", help="use the AI in backend/.env")
    chosen = options.parse_args()
    reset = chosen.reset

    load_env_file()
    if not chosen.live:
        os.environ["AI_MODE"] = "mock"
    settings = get_settings()
    if not settings.reviewer_token:
        raise SystemExit("Set REVIEWER_TOKEN in backend/.env first.")
    if reset:
        settings.database_path.unlink(missing_ok=True)
        shutil.rmtree(settings.upload_folder, ignore_errors=True)

    with TestClient(create_app()) as client:
        text = seed(client, {"X-Reviewer-Token": settings.reviewer_token})
    target = DATA_FOLDER / "demo_access.txt"
    target.write_text(text, encoding="utf-8")
    print(f"\nApplicant sign-in details: {target}")


if __name__ == "__main__":
    main()
