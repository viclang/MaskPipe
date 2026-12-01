"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.south_africa.za_phone_number_recognizer.ZaTelephoneNumberRecognizer."""

# BEGIN GENERATED: imports
from typing import Literal

import phonenumbers
from phonenumbers.phonenumberutil import PhoneNumberType
from spacy.tokens import Doc

from maskpipe.entities.entity import ContextPattern, Entity

# END GENERATED: imports

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "phone",
                        "number",
                        "telephone",
                        "cell",
                        "cellphone",
                        "mobile",
                        "call",
                        "cellular",
                        "handset",
                        "landline",
                        "tel",
                        "sms",
                        "whatsapp",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "contact"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "home"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "work"}, {"LEMMA": "number"}], "score": 0.35},
    {"pattern": [{"LEMMA": "office"}, {"LEMMA": "number"}], "score": 0.35},
]
# END GENERATED: context_patterns

# BEGIN GENERATED: custom_matcher
LineClassification = Literal["mobile", "telephone"]


def _classify_by_nsn_prefix(nsn: str) -> LineClassification | None:
    if not nsn:
        return None
    first_digit = nsn[0]
    if first_digit in "67":
        return "mobile"
    if nsn.startswith(("80", "86", "87")):
        return "telephone"
    if first_digit == "8":
        return "mobile"
    if first_digit in "123459":
        return "telephone"
    return None


def _classify(parsed_number: phonenumbers.PhoneNumber) -> str | None:
    number_type = phonenumbers.number_type(parsed_number)
    if number_type in frozenset({1, 2}):
        return "mobile"
    if number_type in frozenset({0, 3, 4, 5, 6, 7, 8, 9}):
        return "telephone"
    if number_type != PhoneNumberType.UNKNOWN:
        return None
    return _classify_by_nsn_prefix(str(parsed_number.national_number))


def _analyze(text: str):
    results = []
    for match in phonenumbers.PhoneNumberMatcher(text, "ZA", leniency=1):
        parsed_number = match.number
        if phonenumbers.region_code_for_number(parsed_number) != "ZA":
            continue
        classification = _classify(parsed_number)
        if classification != "telephone":
            continue
        results.append((match.start, match.end, 0.4))
    return results


def _custom_matcher(doc: Doc) -> list[tuple[int, int, float]]:
    spans = []
    for char_start, char_end, score in _analyze(doc.text):
        span = doc.char_span(char_start, char_end, alignment_mode="expand")
        if span:
            spans.append((span.start, span.end, score))
    return spans


# END GENERATED: custom_matcher

ZA_TELEPHONE_NUMBER = Entity(
    label="ZA_TELEPHONE_NUMBER",
    custom_matcher=_custom_matcher,
    context_patterns=_CONTEXT_PATTERNS,
)
