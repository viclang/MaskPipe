"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_fuehrerschein_recognizer.DeFuehrerscheinRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.35, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[A-Z]{2}\d{8}[A-Z0-9]\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "führerscheinnummer",
                        "führerschein",
                        "fahrerlaubnis",
                        "fahrerlaubnisnummer",
                        "fahrerlaubnisklasse",
                        "führerscheininhaber",
                        "fev",
                        "kba",
                        "kraftfahrt-bundesamt",
                        "dokument-nr",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "driving"}, {"LEMMA": "licence"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driving"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driver's"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "licence"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "license"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "dokument"}, {"LEMMA": "nr"}], "score": 0.35},
    {"pattern": [{"LEMMA": "feld"}, {"LEMMA": "5"}], "score": 0.35},
]
# END GENERATED: context_patterns

DE_FUEHRERSCHEIN = Entity(
    label="DE_FUEHRERSCHEIN",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
