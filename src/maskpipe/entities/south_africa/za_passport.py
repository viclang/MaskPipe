"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_passport_recognizer.ZaPassportRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.2, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[ADMT]\d{8}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["passport", "dha"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "travel"}, {"LEMMA": "document"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "south"}, {"LEMMA": "african"}, {"LEMMA": "passport"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "rsa"}, {"LEMMA": "passport"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    text = pattern_text.upper()
    if len(text) != 9:
        return False
    if text[0] not in frozenset({"A", "D", "M", "T"}):
        return False
    return text[1:].isdigit()


# END GENERATED: validator

ZA_PASSPORT = Entity(
    label="ZA_PASSPORT",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
