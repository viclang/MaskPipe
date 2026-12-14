"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.finland.fi_personal_identity_code_recognizer.FiPersonalIdentityCodeRecognizer."""

# BEGIN GENERATED: imports
from datetime import datetime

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
                    "REGEX": r"(?i)\b(\d{6})([-+ABCDEFYXWVU])(\d{3})([0123456789ABCDEFHJKLMNPRSTUVWXY])\b"
                }
            }
        ],
    },
    {
        "score": 0.1,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)(\d{6})([-+ABCDEFYXWVU])(\d{3})([0123456789ABCDEFHJKLMNPRSTUVWXY])"
                }
            }
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["hetu", "henkilötunnus", "personbeteckningen"]}}],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "personal"}, {"LEMMA": "identity"}, {"LEMMA": "code"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    if len(pattern_text) != 11:
        return False
    date_part = pattern_text[0:6]
    century_by_separator = {
        "+": 1800,
        "-": 1900,
        "Y": 1900,
        "X": 1900,
        "W": 1900,
        "V": 1900,
        "U": 1900,
        "A": 2000,
        "B": 2000,
        "C": 2000,
        "D": 2000,
        "E": 2000,
        "F": 2000,
    }
    century = century_by_separator.get(pattern_text[6], 2000)
    try:
        datetime(
            century + int(date_part[4:6]), int(date_part[2:4]), int(date_part[0:2])
        )
    except ValueError:
        return False
    individual_number = pattern_text[7:10]
    control_character = pattern_text[-1].upper()
    valid_control_characters = "0123456789ABCDEFHJKLMNPRSTUVWXY"
    number_to_check = int(date_part + individual_number)
    return valid_control_characters[number_to_check % 31] == control_character


# END GENERATED: validator

FI_PERSONAL_IDENTITY_CODE = Entity(
    label="FI_PERSONAL_IDENTITY_CODE",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
