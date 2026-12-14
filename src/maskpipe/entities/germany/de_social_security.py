"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_social_security_recognizer.DeSocialSecurityRecognizer."""

# BEGIN GENERATED: imports
import re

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
                    "REGEX": r"(?i)\b\d{2}(0[1-9]|[12]\d|3[01]|5[1-9]|[67]\d|8[01])(0[1-9]|1[0-2])\d{2}[A-Z]\d{2}[0-9]\b"
                }
            }
        ],
    },
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{8}[A-Z]\d{3}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "rentenversicherungsnummer",
                        "sozialversicherungsnummer",
                        "versicherungsnummer",
                        "rvnr",
                        "svnr",
                        "sv-nummer",
                        "rente",
                        "rentenversicherung",
                        "drv",
                        "sozialversicherung",
                        "sozialversicherungsausweis",
                        "rentenausweis",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "deutsche"}, {"LEMMA": "rentenversicherung"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    pattern_text = pattern_text.upper().strip()
    if len(pattern_text) != 12:
        return False
    if not re.match("^\\d{8}[A-Z]\\d{3}$", pattern_text):
        return False
    day = int(pattern_text[2:4])
    month = int(pattern_text[4:6])
    if not (1 <= day <= 31 or 51 <= day <= 81):
        return False
    if not 1 <= month <= 12:
        return False
    letter = pattern_text[8]
    letter_val = str(ord(letter) - ord("A") + 1).zfill(2)
    effective = pattern_text[:8] + letter_val + pattern_text[9:11]
    check_digit = int(pattern_text[11])
    weights = [2, 1, 2, 5, 7, 1, 2, 1, 2, 1, 2, 1]
    total = 0
    for digit_char, weight in zip(effective, weights, strict=False):
        product = int(digit_char) * weight
        total += product // 10 + product % 10
    return total % 10 == check_digit


# END GENERATED: validator

DE_SOCIAL_SECURITY = Entity(
    label="DE_SOCIAL_SECURITY",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
