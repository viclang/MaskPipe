"""Context words translated from a Presidio recognizer confirm a match.

The sample test compares detection with context switched off, so this covers the
other half of a generated entity: its context words raise a match's score by the
boost the generator was given.
"""

import pytest
import spacy

from maskpipe import PipelineBuilder
from maskpipe.entities import Entity

pytest.importorskip("presidio_analyzer")
from presidio_converter import PresidioConverter  # noqa: E402

PRESIDIO_CONTEXT = ["ssn", "social security"]


def known_gap(reason):
    return pytest.mark.xfail(strict=True, reason=reason)


@pytest.mark.parametrize(
    "boost, text, expected_score",
    [
        (0.35, "Mijn ssn is 123456789", 0.45),
        (0.35, "Social security: 123456789", 0.45),
        (0.35, "Nummer 123456789", 0.1),
        pytest.param(
            0.25,
            "SSN 123456789",
            0.35,
            marks=known_gap("4.7: ContextEnhancer adds its default 0.35"),
        ),
    ],
)
def test_converted_context_words_raise_a_match_by_the_generators_boost(
    boost, text, expected_score
):
    converter = PresidioConverter(context_boost=boost)
    entity = Entity(
        label="TEST_ID",
        patterns=converter.translate_pattern(r"\b\d{9}\b", 0.1),
        context_patterns=converter.translate_context(PRESIDIO_CONTEXT),
    )
    builder = PipelineBuilder(spacy.load("nl_core_news_sm", disable=["ner"]))
    builder.add_entities([entity])

    doc = builder.build()(text)

    assert [span._.score for span in doc.spans["sc"]] == [pytest.approx(expected_score)]
