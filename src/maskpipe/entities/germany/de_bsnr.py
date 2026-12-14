"""Entity generated from presidio_analyzer.predefined_recognizers.country_specific.germany.de_bsnr_recognizer.DeBsnrRecognizer."""

# BEGIN GENERATED: imports
from spacy.tokens import Span

from maskpipe.entities.entity import ContextPattern, Entity, Pattern

# END GENERATED: imports

# BEGIN GENERATED: patterns
_PATTERNS: list[Pattern] = [
    {"score": 0.2, "pattern": [{"TEXT": {"REGEX": r"(?i)\b\d{9}\b"}}]},
]
# END GENERATED: patterns

# BEGIN GENERATED: context_patterns
_CONTEXT_PATTERNS: list[ContextPattern] = [
    {
        "pattern": [
            {
                "LEMMA": {
                    "IN": [
                        "betriebsstättennummer",
                        "betriebsstätten-nummer",
                        "bsnr",
                        "betriebsstätte",
                        "praxisnummer",
                        "arztpraxis",
                        "praxis",
                        "kv-nummer",
                        "praxisadresse",
                        "praxisstandort",
                        "nebenbetriebsstätte",
                        "hauptbetriebsstätte",
                        "behandlungsort",
                        "vertragsarztpraxis",
                    ]
                }
            }
        ],
        "score": 0.35,
    },
    {
        "pattern": [{"LEMMA": "kassenärztliche"}, {"LEMMA": "vereinigung"}],
        "score": 0.35,
    },
    {"pattern": [{"LEMMA": "kv"}, {"LEMMA": "nummer"}], "score": 0.35},
]
# END GENERATED: context_patterns


# BEGIN GENERATED: validator
def _validator(span: Span) -> bool:
    pattern_text = span.text
    pattern_text = pattern_text.strip()
    if len(pattern_text) != 9 or not pattern_text.isdigit():
        return False
    if pattern_text == "000000000":
        return False
    return None


# END GENERATED: validator

DE_BSNR = Entity(
    label="DE_BSNR",
    patterns=_PATTERNS,
    validator=_validator,
    context_patterns=_CONTEXT_PATTERNS,
)
