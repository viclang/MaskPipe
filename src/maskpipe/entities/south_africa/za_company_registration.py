"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_company_registration_recognizer.ZaCompanyRegistrationRecognizer."""

# BEGIN GENERATED: imports
from datetime import date

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.4,
        "pattern": [{"TEXT": {"REGEX": r"(?i)\b(?:19|20)\d{2}/\d{6}/\d{2}\b"}}],
    },
    {
        "score": 0.4,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?:19|20)\d{2}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{6}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{2}\b"}},
        ],
    },
    {
        "score": 0.3,
        "pattern": [{"TEXT": {"REGEX": r"(?i)\b(?:CK|K|T|W|B|M|N|NR)\d{4}/\d{6}\b"}}],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?:CK|K|T|W|B|M|N|NR)\d{4}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{6}\b"}},
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": "cipc"}], "score": 0.35},
    {"pattern": [{"LEMMA": "company"}, {"LEMMA": "registration"}], "score": 0.35},
    {"pattern": [{"LEMMA": "registration"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "close"}, {"LEMMA": "corporation"}], "score": 0.35},
    {"pattern": [{"LEMMA": "company"}, {"LEMMA": "reg"}], "score": 0.35},
    {"pattern": [{"LEMMA": "enterprise"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validate_modern_format(text: str) -> bool:
    parts = text.split("/")
    if len(parts) != 3:
        return False
    year_part, sequence_part, type_part = parts
    if not (year_part.isdigit() and sequence_part.isdigit() and type_part.isdigit()):
        return False
    if len(year_part) != 4 or len(sequence_part) != 6 or len(type_part) != 2:
        return False
    year = int(year_part)
    return 1800 <= year <= date.today().year


def _validate_legacy_format(text: str) -> bool:
    slash_index = text.index("/")
    prefix = text[:slash_index]
    sequence = text[slash_index + 1 :]
    if not sequence.isdigit() or len(sequence) != 6:
        return False
    for legacy_prefix in sorted(
        frozenset({"B", "CK", "K", "M", "N", "NR", "T", "W"}), key=len, reverse=True
    ):
        if prefix.startswith(legacy_prefix):
            year_part = prefix[len(legacy_prefix) :]
            if len(year_part) == 4 and year_part.isdigit():
                year = int(year_part)
                return 1800 <= year <= date.today().year
    return False


def _validator(span: Span) -> bool:
    pattern_text = span.text
    text = pattern_text.upper()
    parts = text.split("/")
    if len(parts) == 3 and parts[0].isdigit():
        return bool(_validate_modern_format(text))
    if len(parts) == 2:
        return bool(_validate_legacy_format(text))
    return False


# END GENERATED: validator

ZA_COMPANY_REGISTRATION = Entity(
    label="ZA_COMPANY_REGISTRATION",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
