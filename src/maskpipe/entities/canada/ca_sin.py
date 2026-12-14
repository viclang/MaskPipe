"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.canada.ca_sin_recognizer.CaSinRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.05, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[1-79]\d{8}\b"}}]},
    {
        "score": 0.5,
        "pattern": [{"TEXT": {"REGEX": r"(?i)\b[1-79]\d{2}([- ])\d{3}\1\d{3}\b"}}],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["sin", "canada", "nas"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "sin"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "social"}, {"LEMMA": "insurance"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "social"}, {"LEMMA": "insurance"}, {"LEMMA": "number"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "numéro"}, {"LEMMA": "nas"}], "score": 0.35},
    {
        "pattern": [
            {"LEMMA": "numéro"},
            {"LEMMA": "d'assurance"},
            {"LEMMA": "sociale"},
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "assurance"}, {"LEMMA": "sociale"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _luhn_valid(digits: str) -> bool:
    total = 0
    for i, digit in enumerate(reversed(digits)):
        n = int(digit)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def _validator(span: Span) -> bool:
    pattern_text = span.text
    only_digits = "".join(c for c in pattern_text if c.isdigit())
    return _luhn_valid(only_digits)


# END GENERATED: validator

CA_SIN = Entity(
    label="CA_SIN",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
