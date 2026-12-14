"""Entity generated from presidio_analyzer.predefined_recognizers.generic.uuid_recognizer.UuidRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.5,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\b"
                }
            }
        ],
    },
    {
        "score": 0.5,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b[0-9A-Fa-f]{8}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b[0-9A-Fa-f]{4}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b[0-9A-Fa-f]{4}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b[0-9A-Fa-f]{4}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b[0-9A-Fa-f]{12}\b"}},
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["uuid", "guid"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "unique"}, {"LEMMA": "identifier"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    if pattern_text.lower() == "00000000-0000-0000-0000-000000000000":
        return False
    groups = pattern_text.split("-")
    if len(groups) != 5 or any(not g for g in groups):
        return False
    version_nibble = groups[2][0].lower()
    if version_nibble not in {"1", "2", "3", "4", "5", "6", "7", "8"}:
        return False
    variant_nibble = groups[3][0].lower()
    return variant_nibble in {"8", "9", "a", "b"}


# END GENERATED: validator

UUID = Entity(
    label="UUID",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
