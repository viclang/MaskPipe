"""Classifying columns of structured data (ADR-0007 to ADR-0011)."""

import pytest

from maskpipe import StructuredAnalyzer
from maskpipe.entities import EMAIL
from maskpipe.entities.nl import NL_BSN

from .helpers import build_pipeline

EMAILS = [
    "anna@example.com",
    "piet.jansen@example.nl",
    "info@bedrijf.nl",
    "k.devries@mail.com",
]
# Valid BSNs written with dots: a weak format that needs confirming context.
DOTTED_BSNS = ["692.015.644", "111.222.333", "123.456.782"]
PLAIN_BSNS = ["692015644", "111222333", "123456782"]


@pytest.fixture(scope="module")
def analyzer():
    return StructuredAnalyzer(build_pipeline([EMAIL]))


@pytest.mark.parametrize(
    "data, expected",
    [
        (
            {"opmerking": [], "email": EMAILS},
            {"opmerking": "NON_PII", "email": "EMAIL"},
        ),
        (
            {"email": EMAILS, "opmerking": []},
            {"email": "EMAIL", "opmerking": "NON_PII"},
        ),
        (
            {"opmerking": [None, " ", "\t"], "email": EMAILS},
            {"opmerking": "NON_PII", "email": "EMAIL"},
        ),
        (
            {"email": EMAILS[:1], "email_2": EMAILS},
            {"email": "EMAIL", "email_2": "EMAIL"},
        ),
    ],
    ids=["empty first", "empty last", "blank first", "shorter first"],
)
def test_every_column_is_classified_whatever_the_other_columns_hold(
    analyzer, data, expected
):
    result = analyzer.analyze(data)

    assert {column: analysis["label"] for column, analysis in result.items()} == (
        expected
    )


@pytest.mark.parametrize(
    "threshold, values, expected_label",
    [
        # strong format: masked, so the column is BSN
        (0.5, PLAIN_BSNS, "BSN"),
        # weak format without context: not masked, so the column is not BSN
        (0.5, DOTTED_BSNS, "NON_PII"),
        # the user lowers the threshold: masked, so the column is BSN
        (0.3, DOTTED_BSNS, "BSN"),
    ],
)
def test_a_column_is_classified_as_pii_only_if_its_values_would_be_masked(
    threshold, values, expected_label
):
    nlp = build_pipeline([NL_BSN], threshold=threshold)
    would_be_masked = any(nlp(value)._.masked != value for value in values)

    result = StructuredAnalyzer(nlp).analyze({"kolom_3": values})

    assert result["kolom_3"]["label"] == expected_label
    assert (expected_label != "NON_PII") == would_be_masked


# One column, four cells: three names and one cell without PII. Each model's
# output is keyed by the cell text, so if a cell got another cell's output, its
# offsets would no longer fit and the column's score would change.
NAMES = ["Anna", "Pieter Jansen", "n.v.t.", "Kees de Vries"]


def _gliner(text):
    if text == "n.v.t.":
        return []
    return [
        {"start": 0, "end": len(text), "text": text, "label": "PERSON", "score": 0.9}
    ]


def _transformers(text):
    if text == "n.v.t.":
        return []
    return [
        {
            "start": 0,
            "end": len(text),
            "word": text,
            "entity_group": "PERSON",
            "score": 0.9,
        }
    ]


def _gliner2(text):
    # batch_extract_entities wraps each result in a list
    people = (
        []
        if text == "n.v.t."
        else [{"text": text, "start": 0, "end": len(text), "confidence": 0.9}]
    )
    return [{"entities": {"PERSON": people}}]


class _OpenMedResult:
    def __init__(self, text):
        self.text = text

    def to_dict(self):
        return {
            "entities": [
                {
                    "start": 0,
                    "end": len(self.text),
                    "label": "PERSON",
                    "confidence": 0.9,
                }
            ]
        }


def _openmed(text):
    # OpenMed returns nothing for a text without entities
    return None if text == "n.v.t." else _OpenMedResult(text)


@pytest.mark.parametrize(
    "adapter, native_output",
    [
        ("analyze_gliner", _gliner),
        ("analyze_transformers", _transformers),
        ("analyze_gliner2", _gliner2),
        ("analyze_openmed", _openmed),
    ],
)
def test_each_model_adapter_classifies_a_column_from_the_models_own_output(
    adapter, native_output
):
    analyzer = StructuredAnalyzer(build_pipeline([]))
    extractor = lambda texts: [native_output(text) for text in texts]  # noqa: E731

    result = getattr(analyzer, adapter)({"naam": NAMES}, extractor)

    # 3 of 4 cells at 0.9
    assert (result["naam"]["label"], result["naam"]["score"]) == (
        "PERSON",
        pytest.approx(0.675),
    )
