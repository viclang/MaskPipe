"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_health_insurance_recognizer.DeHealthInsuranceRecognizer."""

# BEGIN GENERATED: imports
import re

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[A-Z]\d{9}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "krankenversicherungsnummer",
                        "krankenversichertennummer",
                        "versichertennummer",
                        "kvnr",
                        "krankenkasse",
                        "krankenversicherung",
                        "gesundheitskarte",
                        "egk",
                        "gkv",
                        "krankenversicherungsausweis",
                        "versichertenausweis",
                        "versichertenkarte",
                        "aok",
                        "tkk",
                        "barmer",
                        "dak",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "elektronische"}, {"LEMMA": "gesundheitskarte"}],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "gesetzliche"}, {"LEMMA": "krankenversicherung"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    pattern_text = pattern_text.upper().strip()
    if len(pattern_text) != 10:
        return False
    if not re.match("^[A-Z]\\d{9}$", pattern_text):
        return False
    letter = pattern_text[0]
    letter_val = str(ord(letter) - ord("A") + 1).zfill(2)
    effective = letter_val + pattern_text[1:9]
    check_digit = int(pattern_text[9])
    factors = [1, 2, 1, 2, 1, 2, 1, 2, 1, 2]
    total = 0
    for digit_char, factor in zip(effective, factors, strict=False):
        product = int(digit_char) * factor
        if product >= 10:
            product = product // 10 + product % 10
        total += product
    return total % 10 == check_digit


# END GENERATED: validator

DE_HEALTH_INSURANCE = Entity(
    label="DE_HEALTH_INSURANCE",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
