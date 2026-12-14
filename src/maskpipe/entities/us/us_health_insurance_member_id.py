"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.us.us_health_insurance_member_id_recognizer.UsHealthInsuranceMemberIdRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.1,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b(?=[A-Z0-9-]{6,20}\b)(?=[A-Z0-9-]*[A-Z])(?=[A-Z0-9-]*\d)[A-Z]{1,5}-?[A-Z0-9]{5,14}\b"
                }
            }
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["member", "subscriber", "insurance", "policy"]}}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

US_HEALTH_INSURANCE_MEMBER_ID = Entity(
    label="US_HEALTH_INSURANCE_MEMBER_ID",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
