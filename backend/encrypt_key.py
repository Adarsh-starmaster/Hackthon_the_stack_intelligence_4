"""Store the Gemini API key in backend/.env in encrypted form.

    python -m backend.encrypt_key

If .env already holds a plain GEMINI_API_KEY, it is encrypted and the plain text
removed. Otherwise you are asked to paste the key (it is not shown on screen).
"""

import getpass

from backend.config import ENV_FILE
from backend.keystore import KeyStoreError, decrypt, encrypt

PLAIN, SECRET = "GEMINI_API_KEY", "GEMINI_API_KEY_ENCRYPTED"


def protect(path, ask=getpass.getpass):
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else []
    values = dict(line.split("=", 1) for line in lines
                  if "=" in line and not line.lstrip().startswith("#"))
    key = values.get(PLAIN, "").strip().strip("\"'")
    if not key:
        key = ask("Paste the Gemini API key, then press Enter: ").strip()
    if not key:
        raise KeyStoreError("No key was given. Nothing changed.")

    encrypted = encrypt(key)
    if decrypt(encrypted) != key:  # check before the plain key is removed
        raise KeyStoreError("Encryption check failed. Nothing changed.")

    kept = [line for line in lines
            if line.split("=", 1)[0].strip() not in (PLAIN, SECRET)]
    kept.append(f"{SECRET}={encrypted}")
    path.write_text("\n".join(kept) + "\n", encoding="utf-8", newline="\n")


def main():
    try:
        protect(ENV_FILE)
    except KeyStoreError as error:
        raise SystemExit(str(error))
    print(f"Key encrypted in {ENV_FILE}. Restart the backend.")


if __name__ == "__main__":
    main()
