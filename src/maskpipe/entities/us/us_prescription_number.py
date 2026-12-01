"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.us.us_healthcare_admin_recognizers.UsPrescriptionNumberRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.6,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?<=\brx(?:\s*(?:#|no\.?|number|id)\s*:?\s*|\s*:\s*|\s+))(?:RX-?)?\d{6,12}\b"
                }
            }
        ],
    },
    {
        "score": 0.35,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?<=\bprescription(?:\s*(?:#|no\.?|number|id)\s*:?\s*|\s*:\s*|\s+))(?:RX-?)?\d{6,12}\b"
                }
            }
        ],
    },
    {"score": 0.1, "pattern": [{"TEXT": {"REGEX": r"\bRX-?\d{6,12}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["prescription", "pharmacy", "medication"]}}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

US_PRESCRIPTION_NUMBER = Entity(
    label="US_PRESCRIPTION_NUMBER",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
