"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.sweden.se_personnummer_recognizer.SePersonnummerRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\b(\d{6,8})([-+]?)\d{4}\b"}}]},
    {"score": 0.1, "pattern": [{"TEXT": {"REGEX": r"(?i)(\d{6,8})([-+]?)\d{4}"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["personnummer", "ssn", "samordningsnummer"]}}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "svenskt"}, {"LEMMA": "personnummer"}], "score": 0.35},
    {"pattern": [{"LEMMA": "svensk"}, {"LEMMA": "id"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "personal"}, {"LEMMA": "identity"}, {"LEMMA": "number"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _numeric_part(pnr: str) -> str:
    return "".join(filter(str.isdigit, pnr))[-10:]


def _has_valid_date(pnr: str) -> bool:
    try:
        month = int(pnr[2:4])
        day = int(pnr[4:6])
        if day >= 61:
            day -= 60
        return 1 <= month <= 12 and 1 <= day <= 31
    except (ValueError, IndexError):
        return False


def _is_luhn_valid(pnr: str) -> bool:
    digits = [int(d) for d in pnr]
    checksum = digits[-1]
    luhn_sum = 0
    for i, d in enumerate(reversed(digits[:-1])):
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        luhn_sum += d
    return (luhn_sum + checksum) % 10 == 0


def _validator(span: Span) -> bool:
    pattern_text = span.text
    num = _numeric_part(pattern_text)
    if len(num) != 10:
        return False
    if not _has_valid_date(num):
        return False
    return _is_luhn_valid(num)


# END GENERATED: validator

SE_PERSONNUMMER = Entity(
    label="SE_PERSONNUMMER",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
