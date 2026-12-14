"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.philippines.ph_umid_recognizer.PhUmidRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{4}-\d{7}-\d\b"}}]},
    {
        "score": 0.5,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b\d{4}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b\d{7}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b\d\b"}},
        ],
    },
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{12}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {"LEMMA": {"IN": ["umid", "crn", "sss", "gsis", "philhealth", "pag-ibig"]}}
        ],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "unified"}, {"LEMMA": "multi-purpose"}, {"LEMMA": "id"}],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "common"}, {"LEMMA": "reference"}, {"LEMMA": "number"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "umid"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "umid"}, {"LEMMA": "card"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "unified"}, {"LEMMA": "multipurpose"}, {"LEMMA": "id"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

PH_UMID = Entity(
    label="PH_UMID",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
