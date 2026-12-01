"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.us.us_healthcare_admin_recognizers.UsProviderTaxIdRecognizer."""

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
                    "REGEX": r"(?<=\b(?:(?:(?:billing|rendering|healthcare)\s+provider|provider\s+organization|provider)\s+(?:tax\s*(?:id|number|identification\s+number)|tin|ein)|billing\s+provider)(?:\s*(?:#|no\.?|number|id)\s*:?\s*|\s*:\s*|\s+))(?:0[1-6]|1[0-6]|2[0-7]|3[0-9]|4[0-8]|5[0-9]|6[0-8]|7[1-7]|8[0-8]|9[0-5]|9[89])-\d{7}\b"
                }
            }
        ],
    },
    {
        "score": 0.1,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"\b(?:0[1-6]|1[0-6]|2[0-7]|3[0-9]|4[0-8]|5[0-9]|6[0-8]|7[1-7]|8[0-8]|9[0-5]|9[89])-\d{7}\b"
                }
            }
        ],
    },
    {
        "score": 0.1,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"\b(?:0[1-6]|1[0-6]|2[0-7]|3[0-9]|4[0-8]|5[0-9]|6[0-8]|7[1-7]|8[0-8]|9[0-5]|9[89])\b"
                }
            },
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"\b\d{7}\b"}},
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["tax", "tin", "ein", "billing"]}}], "score": 0.35},
]
# END GENERATED: context_patterns

US_PROVIDER_TAX_ID = Entity(
    label="US_PROVIDER_TAX_ID",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
