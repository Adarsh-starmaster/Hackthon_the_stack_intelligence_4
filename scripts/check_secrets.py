"""Stops a commit that contains an API key or a .env file.

    python scripts/check_secrets.py        checks the files staged for commit

It recognises common patterns only. It is a safety net, not a guarantee.
"""

import re
import subprocess
import sys

PATTERNS = {
    "Google API key": r"AIza[0-9A-Za-z_\-]{35}|\bAQ\.[0-9A-Za-z_\-]{30,}",
    "filled-in secret setting":
        r"(?m)^\s*(GEMINI_API_KEY(_ENCRYPTED)?|REVIEWER_TOKEN)\s*=[ \t]*[\"']?[A-Za-z0-9_.\-+/=]{8,}",
}


def find_problems(path, text):
    problems = []
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        problems.append(f"{path}: environment files must not be committed")
    for label, pattern in PATTERNS.items():
        if re.search(pattern, text):
            problems.append(f"{path}: contains a {label}")
    return problems


def git(*arguments):
    return subprocess.run(["git", *arguments], capture_output=True, check=True).stdout


def main():
    staged = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    problems = []
    for path in filter(None, staged.decode("utf-8").split("\0")):
        # Read the staged version, which is what would be committed.
        content = git("show", f":{path}").decode("utf-8", errors="ignore")
        problems += find_problems(path, content)
    if problems:
        print("Commit blocked:\n  " + "\n  ".join(problems))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
