"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_handelsregister_recognizer.DeHandelsregisterRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\bHR[AB]\s*\d{1,6}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "handelsregister",
                        "handelsregisternummer",
                        "amtsgericht",
                        "registergericht",
                        "hra",
                        "hrb",
                        "hr-nummer",
                        "registerauszug",
                        "handelsregistereintrag",
                        "firma",
                        "gesellschaft",
                        "gmbh",
                        "ag",
                        "ug",
                        "kg",
                        "ohg",
                        "einzelkaufmann",
                        "einzelkauffrau",
                        "handelsregisterblattnummer",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

DE_HANDELSREGISTER = Entity(
    label="DE_HANDELSREGISTER",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
