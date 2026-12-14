from spacy.tokens import Span

from .entity import Entity
from .util import luhn_checksum


def _validator(span: Span) -> bool:
    return luhn_checksum("".join(filter(str.isdigit, span.text)))


def _digits(length: int) -> dict:
    return {"IS_DIGIT": True, "LENGTH": length}


CREDIT_CARD = Entity(
    label="CREDIT_CARD",
    patterns=[
        # One token: digits only, or groups joined by hyphens
        {
            "score": 0.6,
            "pattern": [
                {
                    "TEXT": {
                        "REGEX": r"\b3[47]\d{2}[- ]?\d{6}[- ]?\d{5}\b|\b(?:4\d{3}|5[1-5]\d{2}|6(?:011|22[1-9]\d|2[3-9]\d{2}|[4-9]\d{2}|5\d{2}))[- ]?\d{4}[- ]?\d{4}[- ]?(?:\d{4})?\b"
                    }
                }
            ],
        },
        # Groups separated by spaces, which the tokenizer splits:
        # Visa, Mastercard, Discover as 4-4-4-4
        {
            "score": 0.6,
            "pattern": [
                {
                    "TEXT": {
                        "REGEX": r"^(?:4\d{3}|5[1-5]\d{2}|6(?:011|2[2-9]\d|[4-9]\d{2}))$"
                    }
                },
                _digits(4),
                _digits(4),
                _digits(4),
            ],
        },
        # American Express as 4-6-5
        {
            "score": 0.6,
            "pattern": [
                {"TEXT": {"REGEX": r"^3[47]\d{2}$"}},
                _digits(6),
                _digits(5),
            ],
        },
    ],
    validator=_validator,
    context_patterns=[
        {
            "pattern": [
                {"LEMMA": {"IN": ["creditcard", "bankpas", "debetkaart", "betaalpas"]}}
            ]
        },
        {
            "pattern": [
                {"LOWER": {"IN": ["creditcard", "bankpas", "debetkaart", "betaalpas"]}}
            ]
        },
        {
            "pattern": [
                {"LEMMA": "kaart"},
                {"LEMMA": {"IN": ["credit", "debet", "bank"]}},
            ]
        },
        {
            "pattern": [
                {"LOWER": "kaart"},
                {"LOWER": {"IN": ["credit", "debet", "bank"]}},
            ]
        },
    ],
)
