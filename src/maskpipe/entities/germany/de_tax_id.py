"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_tax_id_recognizer.DeTaxIdRecognizer."""

# BEGIN GENERATED: imports
from collections import Counter

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[1-9]\d{10}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "steueridentifikationsnummer",
                        "steuer-id",
                        "steuerid",
                        "idnr",
                        "steuer-idnr",
                        "steuernummer",
                        "bzst",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "steuerliche"}, {"LEMMA": "identifikationsnummer"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "steuerliche"}, {"LEMMA": "identifikation"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "persönliche"}, {"LEMMA": "identifikationsnummer"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "steuer"}, {"LEMMA": "identifikation"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    if len(pattern_text) != 11 or not pattern_text.isdigit():
        return False
    if pattern_text[0] == "0":
        return False
    digits = [int(d) for d in pattern_text]
    if max(Counter(digits[:10]).values()) > 3:
        return False
    product = 10
    for i in range(10):
        total = (digits[i] + product) % 10
        if total == 0:
            total = 10
        product = total * 2 % 11
    check = 11 - product
    if check == 10:
        check = 0
    return check == digits[10]


# END GENERATED: validator

DE_TAX_ID = Entity(
    label="DE_TAX_ID",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
