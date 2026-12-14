"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.sweden.se_organisationsnummer_recognizer.SeOrganisationsnummerRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.6, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{6}[-]?\d{4}\b"}}]},
    {
        "score": 0.6,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b\d{6}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b\d{4}\b"}},
        ],
    },
    {"score": 0.2, "pattern": [{"TEXT": {"REGEX": r"(?i)\d{6}[-]?\d{4}"}}]},
    {
        "score": 0.2,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b\d{6}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b\d{4}\b"}},
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {"LEMMA": {"IN": ["organisationsnummer", "orgnr", "företagsnummer"]}}
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "org"}, {"LEMMA": "nr"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _numeric_part(orgnr: str) -> str:
    return "".join(filter(str.isdigit, orgnr))


def _has_valid_third_digit(number: str) -> bool:
    try:
        return int(number[2]) >= 2
    except (ValueError, IndexError):
        return False


def _is_luhn_valid(number: str) -> bool:
    digits = [int(d) for d in number]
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
    if not _has_valid_third_digit(num):
        return False
    return _is_luhn_valid(num)


# END GENERATED: validator

SE_ORGANISATIONSNUMMER = Entity(
    label="SE_ORGANISATIONSNUMMER",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
