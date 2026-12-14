"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.philippines.ph_passport_recognizer.PhPassportRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.1,
        "pattern": [{"TEXT": {"REGEX": r"(?i)\b(?:[A-Z]\d{7}[A-Z]|[A-Z]{2}\d{7})\b"}}],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["passport", "passport#", "pasaporte", "dfa"]}}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "no"}], "score": 0.35},
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "no."}], "score": 0.35},
    {"pattern": [{"LEMMA": "passport"}, {"LEMMA": "id"}], "score": 0.35},
    {"pattern": [{"LEMMA": "travel"}, {"LEMMA": "document"}], "score": 0.35},
    {"pattern": [{"LEMMA": "philippine"}, {"LEMMA": "passport"}], "score": 0.35},
    {"pattern": [{"LEMMA": "philippines"}, {"LEMMA": "passport"}], "score": 0.35},
    {"pattern": [{"LEMMA": "pasaporte"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns

PH_PASSPORT = Entity(
    label="PH_PASSPORT",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
