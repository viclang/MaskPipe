"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_vat_number_recognizer.ZaVatNumberRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"(?i)\b4\d{9}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["vat", "sars"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "vat"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "vat"}, {"LEMMA": "registration"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tax"}, {"LEMMA": "invoice"}], "score": 0.35},
    {
        "pattern": [{"LEMMA": "value"}, {"LEMMA": "added"}, {"LEMMA": "tax"}],
        "score": 0.35,
    },
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    return (
        len(pattern_text) == 10
        and pattern_text.isdigit()
        and pattern_text.startswith("4")
    )


# END GENERATED: validator

ZA_VAT_NUMBER = Entity(
    label="ZA_VAT_NUMBER",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
