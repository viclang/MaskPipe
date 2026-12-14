"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_tax_number_recognizer.DeTaxNumberRecognizer."""

# BEGIN GENERATED: imports
from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.5, "pattern": [{"TEXT": {"REGEX": r"(?i)\b(0[1-9]|1[0-6])\d{11}\b"}}]},
    {
        "score": 0.4,
        "pattern": [{"TEXT": {"REGEX": r"(?i)(?<!\w)\d{3}/\d{3}/\d{5}(?!\w)"}}],
    },
    {
        "score": 0.4,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<!\w)\d{3}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{3}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{5}(?!\w)\b"}},
        ],
    },
    {
        "score": 0.2,
        "pattern": [{"TEXT": {"REGEX": r"(?i)(?<!\w)\d{2,3}/\d{3,4}/\d{4,5}(?!\w)"}}],
    },
    {
        "score": 0.2,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<!\w)\d{2,3}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{3,4}\b"}},
            {"TEXT": "/"},
            {"TEXT": {"REGEX": r"(?i)\b\d{4,5}(?!\w)\b"}},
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
                    "IN": [
                        "steuernummer",
                        "steuer-nr",
                        "st.-nr",
                        "st-nr",
                        "finanzamt",
                        "umsatzsteuer",
                        "einkommensteuer",
                        "körperschaftsteuer",
                        "gewerbesteuer",
                        "steuerveranlagung",
                        "steuerbescheid",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "steuer"}, {"LEMMA": "nr"}], "score": 0.35},
]
# END GENERATED: context_patterns

DE_TAX_NUMBER = Entity(
    label="DE_TAX_NUMBER",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
