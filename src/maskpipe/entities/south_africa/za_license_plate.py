"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_license_plate_recognizer.ZaLicensePlateRecognizer."""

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
                    "REGEX": r"(?i)\b[A-Z]{2,4}\d{2,4}[A-Z]{0,4}(?:GP|ZN|WP|EC|NC|FS|LP|MP|NW)\b"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[A-Z]{2}\s?\d{2}\s?[A-Z]{2}\s?(?:GP|ZN|WP|EC|NC|FS|LP|MP|NW)\b"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b(?:GP|ZN|WP|EC|NC|FS|LP|MP|NW)\b"}},
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[A-Z]{2,3}\s?\d{2,3}\s?(?:GP|ZN|WP|EC|NC|FS|LP|MP|NW)\b"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{2,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{2,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b(?:GP|ZN|WP|EC|NC|FS|LP|MP|NW)\b"}},
        ],
    },
    {
        "score": 0.3,
        "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{2,3}\s?[A-Z]{2,3}\s?EC\b"}}],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b\d{2,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{2,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\bEC\b"}},
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["registration", "natis", "enatis"]}}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "licence"}, {"LEMMA": "plate"}], "score": 0.35},
    {"pattern": [{"LEMMA": "license"}, {"LEMMA": "plate"}], "score": 0.35},
    {"pattern": [{"LEMMA": "number"}, {"LEMMA": "plate"}], "score": 0.35},
    {"pattern": [{"LEMMA": "vehicle"}, {"LEMMA": "registration"}], "score": 0.35},
    {"pattern": [{"LEMMA": "plate"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    sanitized = sanitize_value(pattern_text, [("-", ""), (" ", "")]).upper()
    if len(sanitized) < 5:
        return False
    suffix = sanitized[-2:]
    if suffix not in frozenset({"EC", "FS", "GP", "LP", "MP", "NC", "NW", "WP", "ZN"}):
        return False
    body = sanitized[:-2]
    return not (not body or not any(char.isalpha() for char in body))


# END GENERATED: validator

ZA_LICENSE_PLATE = Entity(
    label="ZA_LICENSE_PLATE",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
