"""Write sample PDFs and form values to sample_data/output/ for live demos.

    python -m sample_data.generate
"""

import json
from pathlib import Path

from sample_data.cases import build_cases, make_pdf

OUTPUT = Path(__file__).resolve().parent / "output"


def main():
    for case in build_cases():
        folder = OUTPUT / case["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        for document_type in ("identity_proof", "address_proof"):
            target = folder / f"{document_type}.pdf"
            if case[document_type] is None:
                target.unlink(missing_ok=True)
            else:
                target.write_bytes(make_pdf(case[document_type]))
        summary = {key: case[key] for key in ("application", "kyc", "expected")}
        (folder / "case.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Synthetic cases written to {OUTPUT}")


if __name__ == "__main__":
    main()
