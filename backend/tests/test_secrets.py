"""Key encryption and the check that stops secrets being committed. All keys are fake."""

import os

import pytest

from backend.config import get_settings
from backend.encrypt_key import protect
from backend.keystore import KeyStoreError, decrypt, encrypt
from scripts.check_secrets import find_problems

windows_only = pytest.mark.skipif(os.name != "nt", reason="DPAPI is Windows only")
FAKE = "AIza" + "x" * 35  # built here so this file holds no key-shaped text


@windows_only
def test_plain_key_is_replaced_by_an_encrypted_one(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text(f"AI_MODE=gemini\nGEMINI_API_KEY={FAKE}\n", encoding="utf-8")
    protect(env)
    text = env.read_text(encoding="utf-8")
    assert FAKE not in text and "AI_MODE=gemini" in text
    stored = text.split("GEMINI_API_KEY_ENCRYPTED=")[1].strip()
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GEMINI_API_KEY_ENCRYPTED", stored)
    assert get_settings().gemini_api_key == FAKE


@windows_only
def test_damaged_value_is_refused(monkeypatch):
    with pytest.raises(KeyStoreError):
        decrypt(encrypt(FAKE)[:-12])
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GEMINI_API_KEY_ENCRYPTED", "not-valid")
    assert get_settings().gemini_api_key == ""  # AI is then reported as not run


def test_empty_key_changes_nothing(tmp_path):
    env = tmp_path / ".env"
    with pytest.raises(KeyStoreError):
        protect(env, ask=lambda prompt: "")
    assert not env.exists()


@pytest.mark.parametrize("path, text", [
    ("backend/.env", "AI_MODE=mock"),
    ("notes.txt", f"key is {FAKE}"),
    ("backend/.env.example", "GEMINI_API_KEY=abcdefghijklmnop"),
    ("config.txt", "GEMINI_API_KEY_ENCRYPTED=" + "A" * 60),
])
def test_secrets_are_blocked(path, text):
    assert find_problems(path, text)


@pytest.mark.parametrize("path, text", [
    ("backend/.env.example", "GEMINI_API_KEY=\nREVIEWER_TOKEN=\n"),
    ("README.md", "Set `GEMINI_API_KEY` in backend/.env"),
])
def test_placeholders_are_allowed(path, text):
    assert find_problems(path, text) == []
