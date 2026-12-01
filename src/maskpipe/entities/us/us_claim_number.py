"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.us.us_healthcare_admin_recognizers.UsClaimNumberRecognizer."""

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
                    "REGEX": r"(?<=\b(?:claim|medical\s+claim|healthcare\s+claim)(?:\s*(?:#|no\.?|number|id)\s*:?\s*|\s*:\s*|\s+))(?:CLM-?)?\d{6,15}\b"
                }
            }
        ],
    },
    {"score": 0.1, "pattern": [{"TEXT": {"REGEX": r"\bCLM-?\d{6,15}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["claim", "billing"]}}], "score": 0.35},
]
# END GENERATED: context_patterns

US_CLAIM_NUMBER = Entity(
    label="US_CLAIM_NUMBER",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
