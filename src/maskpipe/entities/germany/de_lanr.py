"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_lanr_recognizer.DeLanrRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{9}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "arztnummer",
                        "lanr",
                        "arzt-nr",
                        "arzt-nummer",
                        "vertragsarzt",
                        "kassenarzt",
                        "kbv",
                        "kv-nummer",
                        "rezept",
                        "verschreibung",
                        "hausarzt",
                        "facharzt",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "lebenslange"}, {"LEMMA": "arztnummer"}], "score": 0.35},
    {"pattern": [{"LEMMA": "arzt"}, {"LEMMA": "nr"}], "score": 0.35},
    {"pattern": [{"LEMMA": "niedergelassener"}, {"LEMMA": "arzt"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "kassenärztliche"}, {"LEMMA": "vereinigung"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "behandelnder"}, {"LEMMA": "arzt"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    pattern_text = pattern_text.strip()
    if len(pattern_text) != 9 or not pattern_text.isdigit():
        return False
    weights = [4, 9, 4, 9, 4, 9]
    total = sum(int(d) * w for d, w in zip(pattern_text[:6], weights, strict=False))
    expected_check = (10 - total % 10) % 10
    return int(pattern_text[6]) == expected_check


# END GENERATED: validator

DE_LANR = Entity(
    label="DE_LANR",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
