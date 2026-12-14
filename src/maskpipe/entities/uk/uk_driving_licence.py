"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.uk.uk_driving_licence_recognizer.UkDrivingLicenceRecognizer."""

# BEGIN GENERATED: imports
import re

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.5,
        "pattern": [
            {
                "TEXT": {
                    "REGEX": r"(?i)\b[A-Z9]{5}[0-9](?:0[1-9]|1[0-2]|5[1-9]|6[0-2])(?:0[1-9]|[12][0-9]|3[01])[0-9][A-Z9]{2}[A-Z0-9][A-Z]{2}\b"
                }
            }
        ],
    },
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": "dvla"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driving"}, {"LEMMA": "licence"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driving"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driver's"}, {"LEMMA": "licence"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driver's"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "dl"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "licence"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "license"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    text = pattern_text.upper()
    if text[:5] == "99999":
        return False
    surname = text[:5]
    if not re.match("^[A-Z]+9*$", surname):
        return False
    return None


# END GENERATED: validator

UK_DRIVING_LICENCE = Entity(
    label="UK_DRIVING_LICENCE",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
