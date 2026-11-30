"""Reading text from uploaded PDFs. Document text is untrusted data."""

import io

import pdfplumber


class UnreadableDocument(Exception):
    """The file cannot be opened, is too long, or contains no readable text."""


def read_pdf(data, max_pages=10):
    """Return one text string per page."""
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            if len(pdf.pages) > max_pages:
                raise UnreadableDocument(f"The file has more than {max_pages} pages.")
            pages = [page.extract_text() or "" for page in pdf.pages]
    except UnreadableDocument:
        raise
    except Exception as error:  # pdfplumber raises many types for damaged files
        raise UnreadableDocument("The file could not be opened as a PDF.") from error

    if not any(page.strip() for page in pages):
        raise UnreadableDocument("No readable text was found (it may be a scan or photo).")
    return pages
