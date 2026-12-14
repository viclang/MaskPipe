"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_id_card_recognizer.DeIdCardRecognizer."""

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
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\bT\d{8}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "personalausweis",
                        "ausweis",
                        "personalausweisnummer",
                        "ausweisnummer",
                        "ausweisdokument",
                        "dokumentennummer",
                        "seriennummer",
                        "npa",
                        "personalausweisgesetz",
                        "pauwsg",
                        "bundespersonalausweis",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "neuer"}, {"LEMMA": "personalausweis"}], "score": 0.35},
    {"pattern": [{"LEMMA": "identity"}, {"LEMMA": "card"}], "score": 0.35},
    {"pattern": [{"LEMMA": "national"}, {"LEMMA": "id"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    pattern_text = pattern_text.upper().strip()
    if len(pattern_text) != 9:
        return False
    if pattern_text[0] == "T" and pattern_text[1:].isdigit():
        return None
    if not pattern_text[-1].isdigit():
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

DE_ID_CARD = Entity(
    label="DE_ID_CARD",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
