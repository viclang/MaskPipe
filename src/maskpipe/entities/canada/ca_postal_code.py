"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.canada.ca_postal_code_recognizer.CaPostalCodeRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z] \d[ABCEGHJ-NPRSTV-Z]\d\b"
                }
            }
        ],
    },
    {
        "score": 0.1,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z]\d[ABCEGHJ-NPRSTV-Z]\d\b"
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
                    "IN": ["postcode", "zip", "canada", "ontario", "quebec", "alberta"]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "postal"}, {"LEMMA": "code"}], "score": 0.35},
    {"pattern": [{"LEMMA": "british"}, {"LEMMA": "columbia"}], "score": 0.35},
    {"pattern": [{"LEMMA": "code"}, {"LEMMA": "postal"}], "score": 0.35},
]
# END GENERATED: context_patterns

CA_POSTAL_CODE = Entity(
    label="CA_POSTAL_CODE",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
