"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_passport_recognizer.DePassportRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.4,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[CFGHJKLMNPRTVWXYZ][CFGHJKLMNPRTVWXYZ0-9]{7}[0-9]\b"
                }
            }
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
                        "reisepass",
                        "pass",
                        "passnummer",
                        "reisepassnummer",
                        "passport",
                        "pass-nr",
                        "dokumentennummer",
                        "ausweisdokument",
                        "mrz",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "bundesrepublik"}, {"LEMMA": "deutschland"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    pattern_text = pattern_text.upper().strip()
    if len(pattern_text) != 9 or not pattern_text[-1].isdigit():
        return False
    forbidden = set("ABDEIOQSU")
    if any(c in forbidden for c in pattern_text[:-1]):
        return False
    weights = [7, 3, 1]
    total = 0
    for i, c in enumerate(pattern_text[:-1]):
        if c.isdigit():
            value = int(c)
        elif "A" <= c <= "Z":
            value = ord(c) - ord("A") + 10
        else:
            return False
        total += value * weights[i % 3]
    return total % 10 == int(pattern_text[-1])


# END GENERATED: validator

DE_PASSPORT = Entity(
    label="DE_PASSPORT",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
