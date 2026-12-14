"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.spain.es_passport_recognizer.EsPassportRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.05, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[A-Z]{3}[0-9]{6}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["pasaporte", "passport"]}}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "número"}, {"LEMMA": "de"}, {"LEMMA": "pasaporte"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns

ES_PASSPORT = Entity(
    label="ES_PASSPORT",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
