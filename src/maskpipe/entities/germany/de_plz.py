"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_plz_recognizer.DePlzRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.05,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?!01000\b|99999\b)(0[1-9]\d{3}|[1-9]\d{4})\b"}}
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
                        "plz",
                        "postleitzahl",
                        "postanschrift",
                        "adresse",
                        "wohnort",
                        "ort",
                        "wohnanschrift",
                        "lieferadresse",
                        "rechnungsadresse",
                        "straße",
                        "strasse",
                        "hausnummer",
                        "postfach",
                        "bundesland",
                        "gemeinde",
                        "stadt",
                        "dorf",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

DE_PLZ = Entity(
    label="DE_PLZ",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
