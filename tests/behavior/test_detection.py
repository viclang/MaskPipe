"""Detection picks the right type for a value."""

import pytest

from maskpipe import DocBuilder
from maskpipe.entities import NUMBER
from maskpipe.entities.nl import NL_BSN

from .helpers import build_pipeline, detected


@pytest.fixture(
    scope="module",
    params=[[NL_BSN, NUMBER], [NUMBER, NL_BSN]],
    ids=["bsn-added-first", "number-added-first"],
)
def nlp(request):
    return build_pipeline(request.param)


@pytest.mark.parametrize(
    "text, expected",
    [
        # a valid BSN is a BSN, not just a number
        ("Nummer 692015644", [("692015644", "BSN")]),
        ("Nummer 111222333", [("111222333", "BSN")]),
        # a 9-digit number that fails the elf-proef is just a number
        ("Ordernummer 123456789", [("123456789", "NUMBER")]),
        # an ordinary number is just a number
        ("Huisnummer 42", [("42", "NUMBER")]),
    ],
)
def test_a_number_gets_the_most_specific_label_whatever_order_entities_are_added(
    nlp, text, expected
):
    assert detected(nlp, text) == expected


@pytest.mark.parametrize(
    "text, model_score, expected",
    [
        # the model is confident; the rule alone (weak dotted format) is not
        ("Kenmerk 692.015.644", 0.6, "Kenmerk [BSN]"),
        # the rule is confident; the model alone is not
        ("Kenmerk 692015644", 0.3, "Kenmerk [BSN]"),
    ],
)
def test_a_model_and_a_rule_finding_the_same_value_keep_the_higher_confidence(
    text, model_score, expected
):
    nlp = build_pipeline([NL_BSN])
    start = text.index("6")
    doc = (
        DocBuilder(nlp, text)
        .with_entities(
            [{"start": start, "end": len(text), "label": "BSN", "score": model_score}]
        )
        .build()
    )

    assert nlp(doc)._.masked == expected
