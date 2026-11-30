"""Fixed, repeatable normalisation of dates, names and addresses."""

import re
import unicodedata
from datetime import date, datetime

# "st" is read as "street". A place name such as "St John" is a known limitation.
ADDRESS_ABBREVIATIONS = {
    "rd": "road",
    "st": "street",
    "ave": "avenue",
    "av": "avenue",
    "cres": "crescent",
    "ln": "lane",
    "dr": "drive",
    "blvd": "boulevard",
    "apt": "apartment",
    "no": "number",
}
HONORIFICS = {"mr", "mrs", "ms", "miss", "mx", "dr", "shri", "smt"}

# Slash and hyphen dates are read day first.
DATE_FORMATS = ("%Y-%m-%d", "%d %b %Y", "%d %B %Y", "%d/%m/%Y", "%d-%m-%Y")


def parse_date(text):
    cleaned = " ".join(str(text).replace(",", " ").split())
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, pattern).date()
        except ValueError:
            continue
    return None


def months_before(day, months):
    """The same day of the month, a number of calendar months earlier."""
    month_index = day.year * 12 + day.month - 1 - months
    year, month = divmod(month_index, 12)
    month += 1
    for candidate in (day.day, 30, 29, 28):
        try:
            return date(year, month, min(candidate, day.day))
        except ValueError:
            continue
    raise ValueError("Could not calculate an earlier date.")


def basic(text):
    """Ignore only capitals and repeated spaces."""
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _tokens(text):
    # Punctuation becomes a space. Combining marks are kept for non-Latin names.
    kept = "".join(
        c if unicodedata.category(c)[0] in "LMN" else " " for c in basic(text)
    )
    return kept.split()


def normalise_name(text):
    return " ".join(t for t in _tokens(text) if t not in HONORIFICS)


def normalise_address(text):
    return " ".join(ADDRESS_ABBREVIATIONS.get(t, t) for t in _tokens(text))


def numbers_in(text):
    return sorted(re.findall(r"\d+", text))


def compare(kind, first, second):
    """Return 'same', 'known_variation', 'number_conflict' or 'different'."""
    if basic(first) == basic(second):
        return "same"
    normalise = normalise_name if kind == "full_name" else normalise_address
    if normalise(first) == normalise(second):
        return "known_variation"
    if kind == "address" and numbers_in(first) != numbers_in(second):
        return "number_conflict"
    return "different"
