"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_vat_id_recognizer.DeVatIdRecognizer."""

# BEGIN GENERATED: imports
import re

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\bDE\d{9}\b"}}]},
    {
        "score": 0.4,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\bDE[\s.\-]?\d{3}[\s.\-]?\d{3}[\s.\-]?\d{3}\b"}}
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "umsatzsteuer-identifikationsnummer",
                        "umsatzsteueridentifikationsnummer",
                        "ust-idnr",
                        "ust-id",
                        "ustidnr",
                        "umsatzsteuer-id",
                        "mehrwertsteuer",
                        "vat",
                        "vat-id",
                        "steueridentifikation",
                        "bzst",
                        "finanzamt",
                        "invoice",
                        "rechnung",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "vat"}, {"LEMMA": "id"}], "score": 0.35},
    {
        "pattern": [
            {"LEMMA": "bundeszentralamt"},
            {"LEMMA": "für"},
            {"LEMMA": "steuern"},
        ],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    normalized = re.compile("[\\s.\\-]").sub("", pattern_text.upper())
    if len(normalized) != 11 or not normalized.startswith("DE"):
        return False
    digits = normalized[2:]
    if not digits.isdigit():
        return False
    product = 10
    for i in range(8):
        total = (int(digits[i]) + product) % 10
        if total == 0:
            total = 10
        product = total * 2 % 11
    check = 11 - product
    if check == 10:
        check = 0
    if check == int(digits[8]):
        return True
    return False if False else None


# END GENERATED: validator

DE_VAT_ID = Entity(
    label="DE_VAT_ID",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
