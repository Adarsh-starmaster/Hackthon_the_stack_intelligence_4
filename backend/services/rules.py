"""Checks R1 to R10. R8 (no AI decisions) is enforced by the workflow.

 Produces findings; it never approves or rejects a case.

These rules are assumptions for a fictional bank, not real KYC requirements.
"""

import uuid
from datetime import date

from backend.services.ai import DOCUMENT_FIELDS, AIError, verify_field
from backend.services.matching import compare, months_before, parse_date

REQUIRED_DOCUMENTS = ("identity_proof", "address_proof")
MINIMUM_AGE = 18
ADDRESS_PROOF_MONTHS = 3

DOCUMENT_NAMES = {"identity_proof": "identity proof", "address_proof": "address proof"}
FIELD_NAMES = {
    "full_name": "full name",
    "date_of_birth": "date of birth",
    "id_number": "ID number",
    "expiry_date": "expiry date",
    "address": "address",
    "issue_date": "issue date",
    "signature_name": "signature name",
}


def new_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:16]}"


def show(day):
    return f"{day.day} {day:%B %Y}"


class Check:
    """Collects the observations and findings for one run over one case."""

    def __init__(self, case, kyc, documents, ai, today):
        self.case = case
        self.kyc = kyc
        self.documents = documents  # {type: {"document_id", "pages", "error"}}
        self.ai = ai
        self.today = today
        self.observations = []
        self.findings = []
        self.extraction = {}  # document_id -> (processing_status, mode)

    def observe(self, source_type, field, value, quote, document_id=None,
                page=None, verified=True):
        observation = {
            "observation_id": new_id("OBS"),
            "source_type": source_type,
            "document_id": document_id,
            "field_name": field,
            "field_value": value,
            "source_quote": quote,
            "page_number": page,
            "verified": int(verified),
        }
        self.observations.append(observation)
        return observation

    def find(self, rule_id, field, finding_type, severity, explanation,
             applicant_text, evidence=(), source="rule"):
        self.findings.append(
            {
                "finding_id": new_id("FIND"),
                "rule_id": rule_id,
                "field_name": field,
                "finding_type": finding_type,
                "severity": severity,
                "explanation": explanation,
                "applicant_text": applicant_text,
                "source": source,
                "evidence": [e["observation_id"] for e in evidence],
            }
        )

    def unreadable(self, field, explanation, applicant_text, evidence=()):
        self.find("R7", field, "unreadable_information", "medium", explanation,
                  applicant_text, evidence)

    def read_document(self, document_type):
        """Return {field: observation} holding only verified, unambiguous values."""
        label = DOCUMENT_NAMES[document_type]
        document = self.documents.get(document_type)
        if document is None:
            self.find(
                "R1", document_type, "missing_information", "high",
                f"No {label} was submitted.",
                f"Please upload your {label}.",
            )
            return {}

        document_id = document["document_id"]
        resend = f"Please upload a clear, text-based PDF of your {label}."
        if document["error"]:
            self.extraction[document_id] = ("failed", "")
            self.unreadable(
                document_type,
                f"The {label} could not be read. {document['error']}",
                resend,
            )
            return {}

        try:
            extracted = self.ai.extract(document_type, document["pages"])
        except AIError as error:
            self.extraction[document_id] = ("failed", self.ai.mode)
            self.unreadable(
                document_type,
                f"AI extraction did not run for the {label} ({error}). "
                "Check this document manually.",
                resend,
            )
            return {}
        self.extraction[document_id] = ("processed", self.ai.mode)

        values = {}
        for name in DOCUMENT_FIELDS[document_type]:
            readable = FIELD_NAMES[name]
            matches = [item for item in extracted if item.field == name]
            observed = [
                self.observe(
                    "document", name, item.value, item.quote, document_id,
                    item.page, verify_field(item, document["pages"]),
                )
                for item in matches
            ]
            verified = [o for o in observed if o["verified"]]
            distinct = {
                parse_date(o["field_value"]) or o["field_value"].casefold()
                for o in verified
            }
            if not observed:
                self.unreadable(
                    name, f"The {readable} was not found on the {label}.",
                    f"Please upload a {label} that clearly shows your {readable}.",
                )
            elif len(verified) != len(observed):
                self.unreadable(
                    name,
                    f"An extracted {readable} could not be verified against the "
                    f"text of the {label}.",
                    resend, observed,
                )
            elif len(distinct) > 1:
                self.unreadable(
                    name, f"The {label} shows more than one {readable}.",
                    resend, observed,
                )
            else:
                values[name] = verified[0]
        return values

    def date_of(self, observation, document_label):
        if observation is None:
            return None
        day = parse_date(observation["field_value"])
        if day is None:
            name = FIELD_NAMES[observation["field_name"]]
            self.unreadable(
                observation["field_name"],
                f"The {name} on the {document_label} is not a recognised date.",
                f"Please upload a {document_label} showing the {name} clearly.",
                [observation],
            )
        return day

    def check_age(self, born, evidence):
        today = self.today
        age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
        if age < MINIMUM_AGE:
            self.find(
                "R2", "date_of_birth", "material_conflict", "high",
                f"The date of birth gives an age of {age}. The minimum is {MINIMUM_AGE}.",
                f"Applicants must be at least {MINIMUM_AGE}. Please check your date of birth.",
                [evidence],
            )

    def compare_text(self, field, form, document, label, rule_id="R6"):
        if document is None:
            return
        first, second = form["field_value"], document["field_value"]
        outcome = compare(field, first, second)
        if outcome == "same":
            return
        name = FIELD_NAMES[field]
        fix = ("correct your KYC declaration or your application"
               if rule_id == "R9" else "correct your application or upload a matching document")
        ask = (
            f'Your {name} is "{first}" on your application and "{second}" on your '
            f"{label}. Please {fix}."
        )
        evidence = [form, document]
        differs = f"The {name} differs between the application and the {label}."

        if outcome == "known_variation":
            self.find(rule_id, field, "likely_harmless_variation", "info",
                      f"{differs} It matches after standard formatting is applied.",
                      ask, evidence, "lookup")
        elif outcome == "number_conflict":
            self.find(rule_id, field, "material_conflict", "high",
                      f"{differs} The numbers in the two addresses are different.",
                      ask, evidence)
        else:
            try:
                answer = self.ai.classify(field, first, second)
            except AIError as error:
                self.find(rule_id, field, "field_mismatch", "medium",
                          f"{differs} AI classification did not run ({error}).",
                          ask, evidence)
                return
            harmless = answer.classification == "likely_harmless"
            self.find(
                rule_id, field,
                "likely_harmless_variation" if harmless else "field_mismatch",
                "low" if harmless else "medium",
                f"{differs} AI suggestion: {answer.reason}",
                ask, evidence, "mock" if self.ai.mode == "mock" else "ai",
            )

    def check_declaration(self, form_name):
        """R1 (declaration present), R9 (signature) and R10 (explanation needed)."""
        kyc = self.kyc
        if kyc is None:
            self.find(
                "R1", "kyc_declaration", "missing_information", "high",
                "No KYC declaration was submitted.",
                "Please complete and sign your KYC declaration.",
            )
            return

        def declared(field, label, value):
            return self.observe("kyc_declaration", field, value, f"{label}: {value}")

        signature = declared("signature_name", "Signed by", kyc["signature_name"])
        self.compare_text("full_name", form_name, signature,
                          "KYC declaration signature", "R9")

        reasons = []
        if kyc["politically_exposed"]:
            reasons.append(declared("politically_exposed",
                                    "Politically exposed person", "Yes"))
        if kyc["foreign_tax_resident"]:
            reasons.append(declared("foreign_tax_resident",
                                    "Tax resident outside the country", "Yes"))
        if reasons and not kyc["additional_details"].strip():
            self.find(
                "R10", "additional_details", "missing_information", "medium",
                "The KYC declaration answers Yes to a question that needs an "
                "explanation, and none was given.",
                "Please add details to your KYC declaration explaining your Yes "
                "answer about political exposure or foreign tax residency.",
                reasons,
            )

    def run(self):
        form = {
            name: self.observe(
                "application_form", name, self.case[name],
                f"{FIELD_NAMES[name]}: {self.case[name]}",
            )
            for name in ("full_name", "date_of_birth", "address")
        }
        self.check_declaration(form["full_name"])
        identity = self.read_document("identity_proof")
        address = self.read_document("address_proof")

        form_born = parse_date(form["date_of_birth"]["field_value"])
        id_born = self.date_of(identity.get("date_of_birth"), "identity proof")

        self.check_age(form_born, form["date_of_birth"])
        if id_born and id_born != form_born:
            self.check_age(id_born, identity["date_of_birth"])
            self.find(
                "R5", "date_of_birth", "material_conflict", "high",
                "The date of birth differs between the application and the identity proof.",
                f"Your date of birth is {show(form_born)} on your application and "
                f"{show(id_born)} on your identity proof. Please correct your "
                "application or upload an identity proof with the correct date.",
                [form["date_of_birth"], identity["date_of_birth"]],
            )

        expiry = self.date_of(identity.get("expiry_date"), "identity proof")
        if expiry and expiry < self.today:
            self.find(
                "R3", "expiry_date", "expired_document", "high",
                f"The identity proof expired on {show(expiry)}.",
                f"Your identity proof expired on {show(expiry)}. "
                "Please upload one that is still valid.",
                [identity["expiry_date"]],
            )

        issued = self.date_of(address.get("issue_date"), "address proof")
        if issued:
            if issued > self.today:
                self.find(
                    "R4", "issue_date", "material_conflict", "high",
                    f"The address proof has a future issue date, {show(issued)}.",
                    "Your address proof is dated in the future. Please upload a "
                    "correctly dated one.",
                    [address["issue_date"]],
                )
            elif issued < months_before(self.today, ADDRESS_PROOF_MONTHS):
                self.find(
                    "R4", "issue_date", "expired_document", "medium",
                    f"The address proof was issued on {show(issued)}, more than "
                    f"{ADDRESS_PROOF_MONTHS} months ago.",
                    f"Your address proof is dated {show(issued)}. Please upload one "
                    f"issued within the last {ADDRESS_PROOF_MONTHS} months.",
                    [address["issue_date"]],
                )

        self.compare_text("full_name", form["full_name"],
                          identity.get("full_name"), "identity proof")
        self.compare_text("full_name", form["full_name"],
                          address.get("full_name"), "address proof")
        self.compare_text("address", form["address"],
                          address.get("address"), "address proof")
        return self


def run_check(case, kyc, documents, ai, today=None):
    return Check(case, kyc, documents, ai, today or date.today()).run()
