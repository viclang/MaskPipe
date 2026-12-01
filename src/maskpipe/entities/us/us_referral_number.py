"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.us.us_healthcare_admin_recognizers.UsReferralNumberRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.35,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?<=\b(?:referral|infusion\s+referral)(?:\s*(?:#|no\.?|number|id)\s*:?\s*|\s*:\s*|\s+))(?:(?:REF|INF)-?)?\d{6,12}\b"
                }
            }
        ],
    },
    {"score": 0.1, "pattern": [{"TEXT": {"REGEX": r"\b(?:REF|INF)-?\d{6,12}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {"LEMMA": {"IN": ["referral", "infusion", "specialty", "referring"]}}
        ],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

US_REFERRAL_NUMBER = Entity(
    label="US_REFERRAL_NUMBER",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
