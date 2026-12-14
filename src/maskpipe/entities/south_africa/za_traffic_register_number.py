"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_traffic_register_number_recognizer.ZaTrafficRegisterNumberRecognizer."""

# BEGIN GENERATED: imports
from datetime import date

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.05, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{13}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["trn", "enatis", "natis"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "traffic"}, {"LEMMA": "register"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "traffic"}, {"LEMMA": "register"}, {"LEMMA": "number"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "vehicle"}, {"LEMMA": "register"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _has_valid_birth_date(date_part: str) -> bool:
    month = int(date_part[2:4])
    day = int(date_part[4:6])
    year_suffix = int(date_part[:2])
    today = date.today()
    pivot = today.year % 100
    century = 1900 if year_suffix > pivot else 2000
    try:
        birth_date = date(century + year_suffix, month, day)
    except ValueError:
        return False
    return birth_date <= today


def _is_luhn_valid(value: str) -> bool:
    digits = [int(digit) for digit in value]
    checksum = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        if index % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def _id_validator_validate_result(pattern_text: str) -> bool:
    if len(pattern_text) != 13 or not pattern_text.isdigit():
        return False
    if not _has_valid_birth_date(pattern_text[:6]):
        return False
    if pattern_text[10] not in frozenset({"0", "1", "2"}):
        return False
    if pattern_text[11] not in frozenset({"8", "9"}):
        return False
    return bool(_is_luhn_valid(pattern_text))


def _validator(span: Span) -> bool:
    pattern_text = span.text
    if len(pattern_text) != 13 or not pattern_text.isdigit():
        return False
    return not _id_validator_validate_result(pattern_text)


# END GENERATED: validator

ZA_TRAFFIC_REGISTER_NUMBER = Entity(
    label="ZA_TRAFFIC_REGISTER_NUMBER",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
