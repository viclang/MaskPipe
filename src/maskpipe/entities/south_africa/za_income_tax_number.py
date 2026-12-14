"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_income_tax_number_recognizer.ZaIncomeTaxNumberRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.05, "pattern": [{"TEXT": {"REGEX": r"(?i)\b[01239]\d{9}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": {"IN": ["sars", "itr", "taxpayer"]}}], "score": 0.35},
    {"pattern": [{"LEMMA": "tax"}, {"LEMMA": "reference"}], "score": 0.35},
    {"pattern": [{"LEMMA": "income"}, {"LEMMA": "tax"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tax"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tax"}, {"LEMMA": "registration"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    return (
        len(pattern_text) == 10
        and pattern_text.isdigit()
        and (pattern_text[0] in frozenset({"0", "1", "2", "3", "9"}))
    )


# END GENERATED: validator

ZA_INCOME_TAX_NUMBER = Entity(
    label="ZA_INCOME_TAX_NUMBER",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
