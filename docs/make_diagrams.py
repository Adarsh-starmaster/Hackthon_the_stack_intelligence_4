"""Draws the SVG diagrams in docs/diagrams/.     python docs/make_diagrams.py"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent / "diagrams"
COLOURS = {
    "person": ("#f1f5f9", "#64748b"), "ui": ("#dbeafe", "#1d4ed8"),
    "api": ("#ede9fe", "#6d28d9"), "data": ("#dcfce7", "#15803d"),
    "ai": ("#ffedd5", "#c2410c"),
}
STYLE = (
    "text{font-family:Segoe UI,Arial,sans-serif;fill:#0f172a;text-anchor:middle;"
    "dominant-baseline:middle}.t{font-size:15px;font-weight:600}.s{font-size:12px}"
    ".z{font-size:13px;font-weight:600;text-anchor:start;fill:#475569}"
    ".l{fill:none;stroke:#334155;stroke-width:1.5}"
)


def box(x, y, w, h, title, lines=(), kind="api"):
    fill, stroke = COLOURS[kind]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}"/>']
    top = y + h / 2 - len(lines) * 9
    out.append(f'<text x="{x + w / 2}" y="{top}" class="t">{escape(title)}</text>')
    for i, line in enumerate(lines, start=1):
        out.append(f'<text x="{x + w / 2}" y="{top + i * 18}" class="s">{escape(line)}</text>')
    return "".join(out)


def note(x, y, text):
    return f'<text x="{x}" y="{y}" class="s">{escape(text)}</text>'


def arrow(points, label="", at=None, both=False):
    path = "M" + " L".join(f"{x} {y}" for x, y in points)
    start = ' marker-start="url(#a)"' if both else ""
    out = f'<path d="{path}" class="l" marker-end="url(#a)"{start}/>'
    return out + (note(*at, label) if label else "")


def zone(x, y, w, h, label):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="#94a3b8" '
            f'stroke-dasharray="6 5"/><text x="{x + 14}" y="{y + 20}" class="z">{escape(label)}</text>')


def save(name, width, height, title, parts):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img"><title>{escape(title)}</title><defs><marker id="a" '
        'viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#334155"/></marker></defs>'
        f'<style>{STYLE}</style><rect width="{width}" height="{height}" fill="#ffffff"/>'
        f'{"".join(parts)}</svg>'
    )
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")


def architecture():
    parts = [
        box(150, 15, 220, 46, "Customer", kind="person"),
        box(530, 15, 220, 46, "Bank employee", kind="person"),
        arrow([(360, 61), (360, 123)]), arrow([(740, 61), (740, 123)]),
        zone(40, 90, 820, 132, "frontend/  React, TypeScript, Vite, Tailwind CSS (port 5173)"),
        box(150, 126, 220, 80, "Customer side", ["Apply, KYC, upload,", "track and resubmit"], "ui"),
        box(530, 126, 220, 80, "Employee side", ["Queue, evidence,", "decisions, request"], "ui"),
        arrow([(450, 222), (450, 293)], both=True),
        note(640, 241, "HTTP and JSON with access code or token"),
        zone(40, 258, 820, 245, "backend/  Python, FastAPI (port 8000)"),
        box(300, 295, 300, 68, "API routers and access checks", ["routers/cases.py, routers/review.py"]),
        arrow([(300, 329), (160, 329), (160, 403)]), arrow([(450, 363), (450, 403)]),
        arrow([(600, 329), (740, 329), (740, 403)]),
        box(60, 405, 200, 80, "Document reader", ["pdfplumber", "services/documents.py"]),
        box(320, 405, 260, 80, "Rules and matching", ["R1 to R10", "rules.py, matching.py"]),
        box(640, 405, 200, 80, "AI service", ["Extract, classify, draft", "services/ai.py"], "ai"),
        arrow([(160, 485), (160, 588)], both=True), arrow([(450, 485), (450, 588)], both=True),
        arrow([(740, 485), (740, 588)], both=True),
        zone(40, 535, 570, 150, "database/"),
        box(60, 590, 200, 76, "Uploaded PDFs", ["database/data/uploads"], "data"),
        box(310, 590, 280, 76, "SQLite", ["repository.py, schema.sql", "data/onboarding.db"], "data"),
        box(640, 590, 200, 76, "Gemini API", ["External service,", "or built-in mock"], "ai"),
        note(450, 712, "Only the AI service sends data off the computer, and only in gemini mode."),
    ]
    save("architecture.svg", 900, 735, "System architecture", parts)


def journey():
    steps = [
        ("1. Customer fills forms", "Account opening form and KYC declaration", "person"),
        ("2. Customer uploads documents", "Identity proof and address proof PDFs", "person"),
        ("3. API validates and stores", "Type, size and access checks", "api"),
        ("4. Fields are extracted", "AI quotes are verified against the PDF text", "ai"),
        ("5. Rules and matching", "Missing items, dates and mismatches", "api"),
        ("6. Employee decides each finding", "Accept or reject, with source text", "person"),
        ("7. One request is drafted", "Accepted findings only, template fallback", "ai"),
        ("8. Employee checks and sends", "Customer sees: Action needed", "person"),
        ("9. Customer corrects and resubmits", "Checks run again from step 3", "person"),
    ]
    parts = []
    for i, (title, text, kind) in enumerate(steps):
        y = 20 + i * 90
        parts.append(box(60, y, 420, 62, title, [text], kind))
        if i:
            parts.append(arrow([(270, y - 28), (270, y - 2)]))
    parts += [
        arrow([(480, 771), (730, 771), (730, 231), (482, 231)], "Resubmission", (670, 340)),
        arrow([(480, 501), (600, 501), (600, 578)]),
        box(505, 580, 200, 76, "Nothing accepted", ["Employee marks", "checks complete"], "person"),
        note(375, 840, "Grey: people. Purple: fixed code. Orange: AI assisted. AI never approves or rejects."),
    ]
    save("customer-journey.svg", 750, 865, "Application journey", parts)


def status():
    parts = [
        box(30, 60, 170, 62, "submitted", ["Being filled in"], "ui"),
        box(290, 60, 170, 62, "in_review", ["With an employee"], "api"),
        box(620, 60, 200, 62, "needs_information", ["Customer to act"], "ai"),
        box(290, 220, 170, 62, "complete", ["Checks finished"], "data"),
        arrow([(200, 91), (288, 91)], "check", (244, 76)),
        arrow([(460, 75), (618, 75)], "send request", (539, 60)),
        arrow([(618, 108), (462, 108)], "resubmit", (539, 124)),
        arrow([(375, 122), (375, 218)], "employee completes", (450, 170)),
    ]
    save("case-status.svg", 850, 305, "Case status changes", parts)


def data_model():
    def table(x, y, name, columns):
        return box(x, y, 240, 100, name, columns, "data")

    parts = [
        table(330, 20, "cases", ["case_id (key)", "form details, status", "access_code_hash"]),
        table(20, 20, "audit_log", ["audit_id (key)", "case_id", "actor, action, time"]),
        table(640, 20, "kyc_declarations", ["case_id (key)", "declared answers", "signature_name"]),
        table(20, 190, "findings", ["finding_id (key)", "case_id, check_round", "rule, severity, decision"]),
        table(330, 190, "documents", ["document_id (key)", "case_id, type", "version, status"]),
        table(640, 190, "requests", ["request_id (key)", "case_id", "text, status, sent_at"]),
        table(20, 360, "finding_evidence", ["finding_id", "observation_id", "links the two"]),
        table(330, 360, "field_observations", ["observation_id (key)", "case_id, document_id", "value, quote, page"]),
        arrow([(330, 70), (262, 70)]), arrow([(570, 70), (638, 70)]),
        arrow([(450, 120), (450, 188)]),
        arrow([(540, 120), (540, 155), (760, 155), (760, 188)]),
        arrow([(360, 120), (360, 155), (140, 155), (140, 188)]),
        arrow([(140, 290), (140, 358)]), arrow([(260, 410), (328, 410)]),
        arrow([(450, 290), (450, 358)]),
        note(450, 490, "Every record belongs to a case. field_observations also stores case_id."),
    ]
    save("data-model.svg", 900, 510, "Database tables", parts)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for draw in (architecture, journey, status, data_model):
        draw()
    print(f"Diagrams written to {OUT}")
