"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.turkey.tr_national_id_recognizer.TrNationalIdRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern
from maskpipe.entities.util import sanitize_value

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.3, "pattern": [{"TEXT": {"REGEX": r"\b[1-9][0-9]{10}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {"pattern": [{"LEMMA": "tckn"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tc"}, {"LEMMA": "kimlik"}], "score": 0.35},
    {"pattern": [{"LEMMA": "kimlik"}, {"LEMMA": "no"}], "score": 0.35},
    {"pattern": [{"LEMMA": "kimlik"}, {"LEMMA": "numarası"}], "score": 0.35},
    {"pattern": [{"LEMMA": "tc"}, {"LEMMA": "no"}], "score": 0.35},
    {"pattern": [{"LEMMA": "nüfus"}, {"LEMMA": "cüzdanı"}], "score": 0.35},
    {"pattern": [{"LEMMA": "national"}, {"LEMMA": "id"}], "score": 0.35},
    {"pattern": [{"LEMMA": "turkish"}, {"LEMMA": "id"}], "score": 0.35},
    {"pattern": [{"LEMMA": "türk"}, {"LEMMA": "kimlik"}], "score": 0.35},
]
# END GENERATED: context_patterns

# BEGIN GENERATED: validator
def _validate_checksum(tckn: str) -> bool:
    digits = [int(d) for d in tckn]
    odd_sum = sum((digits[i] for i in range(0, 9, 2)))
    even_sum = sum((digits[i] for i in range(1, 8, 2)))
    tenth = (odd_sum * 7 - even_sum) % 10
    if tenth != digits[9]:
        return False
    eleventh = sum(digits[:10]) % 10
    if eleventh != digits[10]:
        return False
    return True

def _validator(span: Span) -> bool:
    pattern_text = span.text
    sanitized_value = sanitize_value(pattern_text, [])
    if len(sanitized_value) != 11 or not sanitized_value.isdigit():
        return False
    if sanitized_value[0] == '0':
        return False
    return _validate_checksum(sanitized_value)
# END GENERATED: validator

TR_NATIONAL_ID = Entity(
    label="TR_NATIONAL_ID",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
