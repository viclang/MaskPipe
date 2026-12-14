"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.us.us_healthcare_admin_recognizers.UsPriorAuthorizationNumberRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.1, "pattern": [{"TEXT": {"REGEX": r"(?i)\bPA-?\d{6,12}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {"LEMMA": {"IN": ["authorization", "auth", "preauthorization", "approval"]}}
        ],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns

US_PRIOR_AUTHORIZATION_NUMBER = Entity(
    label="US_PRIOR_AUTHORIZATION_NUMBER",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
