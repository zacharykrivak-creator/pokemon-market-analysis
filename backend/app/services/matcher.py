
import re

ALTERED_KEYWORDS = [
    "altered",
    "rebacked",
    "recolored",
    "re-coloured",
    "inked",
    "trimmed",
]

REVIEW_KEYWORDS = [
    "bundle",
]

FOREIGN_LANGUAGE_KEYWORDS = [
    "italian",
    "japanese",
    "french",
    "german",
    "spanish",
    "korean",
    "chinese",
]

EXCLUDED_KEYWORDS = [
    "lot",
    "proxy",
    "custom",
    "reprint",
    "orica",
    "digital",
]

GRADING_PATTERN = re.compile(
    r"\b(PSA|CGC|BGS)\s*(?:GRADE\s*)?(\d{1,2}(?:\.\d)?)\b",
    re.IGNORECASE,
)

CARD_NUMBER_PATTERN = re.compile(
    r"\b(\d{1,3})\s*/\s*(\d{1,3})\b"
)

CONDITION_PATTERNS = [
    (r"\b(?:NM|NM/M|MINT|NEAR MINT)\b", "NM"),
    (r"\b(?:LP|LIGHTLY PLAYED)\b", "LP"),
    (r"\b(?:MP|MODERATELY PLAYED)\b", "MP"),
    (r"\b(?:HP|HEAVILY PLAYED)\b", "HP"),
    (r"\b(?:DMG|DAMAGED|POOR)\b", "DMG"),
    (r"\bPLAYED\b", "MP"),
]


def normalize_text(text):
    """Normalize text for consistent matching."""
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_card_number(title):
    """Extract card numbers such as 4/102."""
    match = CARD_NUMBER_PATTERN.search(title)

    if not match:
        return None

    return f"{match.group(1)}/{match.group(2)}"


def extract_grading(title):
    """Identify grading company and grade."""
    match = GRADING_PATTERN.search(title)

    if not match:
        return None, None

    company = match.group(1).upper()
    grade = float(match.group(2))

    return company, grade


def extract_condition(title):
    """Identify raw card condition from listing text."""
    for pattern, condition in CONDITION_PATTERNS:
        if re.search(pattern, title, re.IGNORECASE):
            return condition

    return None


def get_target_card_number(card):
    """
    Build the complete card number.

    Supports card.number stored as either '4' or '4/102'.
    """
    number = str(card.number)

    if "/" in number:
        return number.replace(" ", "")

    total_cards = card.card_set.total_cards

    if total_cards is None:
        return number

    return f"{number}/{total_cards}"



def match_listing(title, card, condition_raw=None):
    """
    Match an eBay listing against a specific database card.
    """

    normalized_title = normalize_text(title)

    grading_company, grade = extract_grading(title)

    condition = extract_condition(title)

    if condition is None and condition_raw:
        condition = extract_condition(condition_raw)

    def result(status, reason=None):
        return {
            "match_status": status,
            "condition": None if grading_company else condition,
            "grading_company": grading_company,
            "grade": grade,
            "reason": reason,
        }

    # Reject altered cards
    for keyword in ALTERED_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", normalized_title):
            return result("REJECTED", f"Altered card indicator: {keyword}")

    # Reject irrelevant listing types before checking language
    for keyword in EXCLUDED_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", normalized_title):
            return result("REJECTED", f"Contains excluded keyword: {keyword}")

    # Reject known reprints
    if re.search(
        r"\bbase set\s*2\b|\b25th anniversary\b|\bcelebrations\b",
        normalized_title
    ):
        return result("REJECTED", "Different printing or reprint.")

    # Flag bundles for manual review
    for keyword in REVIEW_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", normalized_title):
            return result("REVIEW", f"Potential accessory bundle: {keyword}")

    # Flag foreign-language listings for manual review
    for keyword in FOREIGN_LANGUAGE_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", normalized_title):
            return result("REVIEW", f"Foreign-language indicator: {keyword}")

    # Check Pokemon name
    card_name = normalize_text(card.name)

    if not re.search(rf"\b{re.escape(card_name)}\b", normalized_title):
        return result("REJECTED", f"Pokemon name does not match: {card.name}")

    # Check card number
    found_number = extract_card_number(title)
    target_number = get_target_card_number(card)

    if found_number is None:
        return result("REVIEW", "Card number missing from listing title.")

    if found_number != target_number:
        return result(
            "REJECTED",
            f"Card number mismatch: expected {target_number}, found {found_number}."
        )

    # Check set name
    set_name = normalize_text(card.card_set.name)

    if set_name not in normalized_title:
        is_base_set = "base set" in set_name
        has_wotc = re.search(r"\bwotc\b", normalized_title)

        if not (is_base_set and has_wotc):
            return result("REVIEW", f"Could not verify set: {card.card_set.name}")

    return result("MATCHED", "Pokemon name, card number, and set match.")
