"""SIMULATED access control: one shared reviewer token and a per-case code.

Not production authentication: no user accounts, expiry or rate limiting.
"""

import hashlib
import secrets

from fastapi import Header, HTTPException

from backend.config import get_settings
from database import repository as store


def new_access_code():
    return secrets.token_urlsafe(18)


def hash_code(code):
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def require_reviewer(x_reviewer_token: str = Header(default="")):
    expected = get_settings().reviewer_token
    if not expected:
        raise HTTPException(503, "REVIEWER_TOKEN is not configured on the server.")
    if not secrets.compare_digest(x_reviewer_token.encode(), expected.encode()):
        raise HTTPException(401, "Reviewer token is missing or wrong.")


def require_applicant(case_id: str, x_access_code: str = Header(default="")):
    """Same answer for a wrong code and an unknown case, so cases cannot be probed."""
    try:
        data = store.load_case(get_settings().database_path, case_id)
    except store.NotFound:
        data = None
    saved = data["case"]["access_code_hash"] if data else ""
    if not saved or not secrets.compare_digest(saved, hash_code(x_access_code)):
        raise HTTPException(404, "Case not found.")
    return data
