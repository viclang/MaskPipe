from schwifty import IBAN as schwiftyIBAN
from spacy.tokens import Span

from .entity import Entity


def _iban_validator(span: Span) -> bool:
    return schwiftyIBAN(span.text, allow_invalid=True).is_valid


IBAN = Entity(
    label="IBAN",
    patterns=[
        {
            "score": 0.5,
            "pattern": [
                {
                    "LOWER": {
                        # (?x): spaCy compiles REGEX without flags, so verbose
                        # mode (comments, layout) has to be switched on inline.
                        "REGEX": r"""(?x)                          # https://github.com/microsoft/presidio/blob/main/presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/iban_recognizer.py
                        \b([a-z]{2}[ \-]?[0-9]{2})               # country + check digits
                        (?=(?:[ \-]?[a-z0-9]){9,30})           # look-ahead: ≥9 alphanumerics ahead
                        ((?:[ \-]?[a-z0-9]{3,5}){2})           # 2 mandatory blocks of 3-5 chars
                        ([ \-]?[a-z0-9]{3,5})?                 # optional blocks (up to 5×)
                        ([ \-]?[a-z0-9]{3,5})?
                        ([ \-]?[a-z0-9]{3,5})?
                        ([ \-]?[a-z0-9]{3,5})?
                        ([ \-]?[a-z0-9]{3,5})?
                        ([ \-]?[a-z0-9]{1,3})?\b                   # final 1-3 chars tail
                    """
                    }
                }
            ],
        },
        # Printed in groups of four, which the tokenizer splits:
        # NL91 ABNA 0417 1643 00. Shorter partial matches fail the validator.
        {
            "score": 0.5,
            "pattern": [
                {"TEXT": {"REGEX": r"^[A-Za-z]{2}\d{2}$"}},
                {"TEXT": {"REGEX": r"^[A-Za-z0-9]{4}$"}, "OP": "{2,7}"},
                {"TEXT": {"REGEX": r"^[A-Za-z0-9]{1,3}$"}, "OP": "?"},
            ],
        },
    ],
    validator=_iban_validator,
    context_patterns=[
        # --- Dutch: Official single tokens ---
        {
            "pattern": [
                {
                    "LEMMA": {
                        "IN": [
                            "iban",
                            "bankrekeningnummer",
                            "internationaal",
                            "bankrekening",
                        ]
                    }
                }
            ]
        },
        # --- Dutch: Fuzzy single tokens ---
        {"pattern": [{"LOWER": {"FUZZY": "bankrekeningnummer"}}]},
        {"pattern": [{"LOWER": {"FUZZY1": "iban"}}]},
        {"pattern": [{"LOWER": {"FUZZY1": "bankrekening"}}]},
        # --- Dutch: Multi-token phrases ---
        {"pattern": [{"LEMMA": "internationaal"}, {"LEMMA": "bankrekeningnummer"}]},
        {"pattern": [{"LEMMA": "iban"}, {"LEMMA": "nummer"}]},
        {"pattern": [{"LEMMA": "bank"}, {"LEMMA": "rekeningnummer"}]},
        # --- English: Direct translations ---
        {
            "pattern": [
                {"LEMMA": "international"},
                {"LEMMA": "bank"},
                {"LEMMA": "account"},
                {"LEMMA": "number"},
            ]
        },
        {"pattern": [{"LEMMA": "iban"}, {"LEMMA": "number"}]},
        {"pattern": [{"LEMMA": "bank"}, {"LEMMA": "account"}, {"LEMMA": "number"}]},
    ],
)
