"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.philippines.ph_tin_recognizer.PhTinRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {
        "score": 0.05,
        "pattern": [{"TEXT": {"REGEX": r"(?i)\b(\d{3}-\d{3}-\d{3}(-\d{3})?)\b"}}],
    },
    {"score": 0.01, "pattern": [{"TEXT": {"REGEX": r"(?i)\b(\d{9}|\d{12})\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["tin", "bir", "rdo"]}}], "score": 0.35},
    {
        "pattern": [
            {"LEMMA": "taxpayer"},
            {"LEMMA": "identification"},
            {"LEMMA": "number"},
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "taxpayer"}, {"LEMMA": "id"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tax"}, {"LEMMA": "id"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "revenue"}, {"LEMMA": "district"}, {"LEMMA": "office"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _is_valid_tin(pattern_text: str) -> bool:
    for search, replace in [("-", ""), (" ", "")]:
        pattern_text = pattern_text.replace(search, replace)
    if not pattern_text.isdigit():
        return False
    if len(pattern_text) not in (9, 12):
        return False
    weights = [9, 8, 7, 6, 5, 4, 3, 2]
    total_sum = 0
    for i in range(8):
        total_sum += int(pattern_text[i]) * weights[i]
    remainder = total_sum % 11
    check_digit = int(pattern_text[8])
    return remainder == check_digit


def _validator(span: Span) -> bool:
    pattern_text = span.text
    return _is_valid_tin(pattern_text)


# END GENERATED: validator

PH_TIN = Entity(
    label="PH_TIN",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
