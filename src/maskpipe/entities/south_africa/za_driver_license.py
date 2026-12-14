"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_driver_license_recognizer.ZaDriverLicenseRecognizer."""

# BEGIN GENERATED: imports
import re

from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{6,10}[A-Z0-9]{2,5}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [{"LEMMA": {"IN": ["licence", "license", "enatis", "natis"]}}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "driving"}, {"LEMMA": "licence"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driving"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driver's"}, {"LEMMA": "licence"}], "score": 0.35},
    {"pattern": [{"LEMMA": "driver's"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "drivers"}, {"LEMMA": "licence"}], "score": 0.35},
    {"pattern": [{"LEMMA": "drivers"}, {"LEMMA": "license"}], "score": 0.35},
    {"pattern": [{"LEMMA": "licence"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "license"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    text = pattern_text.upper()
    if not 10 <= len(text) <= 14:
        return False
    if re.fullmatch("\\d{6,10}[A-Z0-9]{2,5}", text) is None:
        return False
    return bool(re.search("[A-Z]", text))


# END GENERATED: validator

ZA_DRIVER_LICENSE = Entity(
    label="ZA_DRIVER_LICENSE",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
