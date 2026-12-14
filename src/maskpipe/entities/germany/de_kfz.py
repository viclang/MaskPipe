"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_kfz_recognizer.DeKfzRecognizer."""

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
                    "REGEX": r"(?i)(?<![\w-])[A-ZÄÖÜ]{1,3}\s[A-Z]{1,2}\s\d{1,4}[EH]?(?!\w)"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<![\w-])[A-ZÄÖÜ]{1,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{1,2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{1,4}[EH]?(?!\w)\b"}},
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)(?<![\w-])[A-ZÄÖÜ]{1,3}-[A-Z]{1,2}-\d{1,4}[EH]?(?!\w)"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<![\w-])[A-ZÄÖÜ]{1,3}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{1,2}\b"}},
            {"TEXT": "-"},
            {"TEXT": {"REGEX": r"(?i)\b\d{1,4}[EH]?(?!\w)\b"}},
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)(?<![\w-])[A-ZÄÖÜ]{1,3}-[A-Z]{1,2}\s\d{1,4}[EH]?(?!\w)"
                }
            }
        ],
    },
    {
        "score": 0.3,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<![\w-])[A-ZÄÖÜ]{1,3}-[A-Z]{1,2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{1,4}[EH]?(?!\w)\b"}},
        ],
    },
    {
        "score": 0.2,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)(?<![\w-])[A-Z]{1,3}\s[A-Z]{1,2}\s\d{1,4}[EH]?(?!\w)"
                }
            }
        ],
    },
    {
        "score": 0.2,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<![\w-])[A-Z]{1,3}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b[A-Z]{1,2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{1,4}[EH]?(?!\w)\b"}},
        ],
    },
    {
        "score": 0.2,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)(?<![\w-])[A-Z]{1,3}-[A-Z]{1,2}\s\d{1,4}[EH]?(?!\w)"
                }
            }
        ],
    },
    {
        "score": 0.2,
        "pattern": [
            {"TEXT": {"REGEX": r"(?i)\b(?<![\w-])[A-Z]{1,3}-[A-Z]{1,2}\b"}},
            {"TEXT": {"REGEX": r"(?i)\b\d{1,4}[EH]?(?!\w)\b"}},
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
                        "kennzeichen",
                        "kfz-kennzeichen",
                        "kraftfahrzeugkennzeichen",
                        "nummernschild",
                        "fahrzeugkennzeichen",
                        "zulassung",
                        "kfz",
                        "fahrzeug",
                        "auto",
                        "pkw",
                        "lkw",
                        "fahrzeugschein",
                        "fahrzeugbrief",
                        "zulassungsbescheinigung",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "amtliches"}, {"LEMMA": "kennzeichen"}], "score": 0.35},
]
# END GENERATED: context_patterns

DE_KFZ = Entity(
    label="DE_KFZ",
    patterns=_PATTERNS,
    validator=None,
    context_patterns=_CONTEXT_PATTERNS,
)
