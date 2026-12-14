"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.turkey.tr_license_plate_recognizer.TrLicensePlateRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern
from maskpipe.entities.util import sanitize_value

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b(0[1-9]|[1-7][0-9]|8[0-1])\s?[A-PR-VY-Z]{1,3}\s?\d{2,4}\b"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(0[1-9]|[1-7][0-9]|8[0-1])\b"}},
            {"TEXT": {"REGEX": r"(?i)\b[A-PR-VY-Z]{1,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{2,4}\b"}},
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b(0[1-9]|[1-7][0-9]|8[0-1])-[A-PR-VY-Z]{1,3}-\d{2,4}\b"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(0[1-9]|[1-7][0-9]|8[0-1])\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b[A-PR-VY-Z]{1,3}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b\d{2,4}\b"}},
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["plaka", "plate", "kayıt"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "araç"}, {"LEMMA": "plakası"}], "score": 0.35},
    {"pattern": [{"LEMMA": "plaka"}, {"LEMMA": "numarası"}], "score": 0.35},
    {"pattern": [{"LEMMA": "kayıt"}, {"LEMMA": "plakası"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tr"}, {"LEMMA": "plaka"}], "score": 0.35},
    {"pattern": [{"LEMMA": "license"}, {"LEMMA": "plate"}], "score": 0.35},
    {"pattern": [{"LEMMA": "number"}, {"LEMMA": "plate"}], "score": 0.35},
    {"pattern": [{"LEMMA": "taşıt"}, {"LEMMA": "plakası"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    sanitized_value = sanitize_value(pattern_text, [("-", ""), (" ", "")])
    if len(sanitized_value) >= 3:
        province_code = sanitized_value[:2]
        if province_code.isdigit():
            code = int(province_code)
            return 1 <= code <= 81
    return None


# END GENERATED: validator

TR_LICENSE_PLATE = Entity(
    label="TR_LICENSE_PLATE",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
