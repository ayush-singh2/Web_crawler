import re


LEGAL_KEYWORDS = [
    "act",
    "section",
    "article",
    "regulation",
    "law",
    "amendment",
    "statute",
    "clause",
    "ordinance"
]

import re


LEGAL_KEYWORDS = [
    "act",
    "section",
    "article",
    "regulation",
    "law",
    "amendment",
    "statute",
    "clause",
    "ordinance"
]


def is_likely_legal_html(html: str) -> bool:
    print("LEGAL VALIDATOR EXECUTED")
    if not html or len(html) < 3000:
        return False

    text = html.lower()

    # Count keyword occurrences
    keyword_hits = 0
    for keyword in LEGAL_KEYWORDS:
        keyword_hits += len(re.findall(rf"\b{keyword}\b", text))

    # Require strong density
    if keyword_hits < 10:
        return False

    # Look for legal-style numbering
    numbering_hits = len(re.findall(r"\b\d+(\.\d+)*\b", text))

    if numbering_hits < 5:
        return False

    return True

def validate_structured_sections(sections):
    if not sections:
        return False

    if not isinstance(sections, list):
        return False

    for sec in sections:
        if not isinstance(sec, dict):
            return False

        if not sec.get("section_id"):
            return False

        if not sec.get("content"):
            return False

    return True