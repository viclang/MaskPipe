"""Contract tests: what real models return becomes spans unchanged.

The adapter tests elsewhere feed hand-written dicts in each model's output format.
These run the real model, so a renamed key or a changed output shape shows up here.
For every entity the model returns, the doc must hold exactly one span with the same
text, label and score.

They download models on first use, so they only run when selected:
    uv run pytest -m models
Each test is skipped when its package is not installed (uv sync --group dev).
"""

import pytest
from spacy.lang.en import English

from maskpipe.doc_builder import DocBuilder

pytestmark = pytest.mark.models

TEXT = "John Smith works at Google in New York."
LABELS = ["person", "organization", "location"]


def _spans(doc):
    return sorted(
        (span.text, span.label_, round(span._.score, 4)) for span in doc.spans["sc"]
    )


def _as_found(entities, label_key, score_key):
    return sorted(
        (TEXT[e["start"] : e["end"]], e[label_key], round(float(e[score_key]), 4))
        for e in entities
    )


def test_every_gliner_entity_becomes_one_span():
    gliner = pytest.importorskip("gliner")
    model = gliner.GLiNER.from_pretrained("urchade/gliner_small-v2.1")
    entities = model.predict_entities(TEXT, LABELS)
    expected = _as_found(entities, "label", "score")
    assert expected, "the model found nothing, so there is nothing to compare"

    doc = DocBuilder(English(), TEXT).with_gliner(entities).build()

    assert _spans(doc) == expected


def test_every_transformers_entity_becomes_one_span():
    transformers = pytest.importorskip("transformers")
    ner = transformers.pipeline(
        "ner", model="dslim/distilbert-NER", aggregation_strategy="simple"
    )
    entities = ner(TEXT)
    expected = _as_found(entities, "entity_group", "score")
    assert expected, "the model found nothing, so there is nothing to compare"

    doc = DocBuilder(English(), TEXT).with_transformers(entities).build()

    assert _spans(doc) == expected


def test_every_gliner2_entity_becomes_one_span():
    gliner2 = pytest.importorskip("gliner2")
    model = gliner2.GLiNER2.from_pretrained("fastino/gliner2-base-v1")
    result = model.extract_entities(
        TEXT, LABELS, include_confidence=True, include_spans=True
    )
    expected = sorted(
        (TEXT[e["start"] : e["end"]], label, round(float(e["confidence"]), 4))
        for label, found in result["entities"].items()
        for e in found
    )
    assert expected, "the model found nothing, so there is nothing to compare"

    doc = DocBuilder(English(), TEXT).with_gliner2(result).build()

    assert _spans(doc) == expected


def test_every_openmed_entity_becomes_one_span():
    openmed = pytest.importorskip("openmed")
    result = openmed.extract_pii(TEXT, "OpenMed/OpenMed-PII-ClinicalE5-Small-33M-v1")
    expected = _as_found(result.to_dict()["entities"], "label", "confidence")
    assert expected, "the model found nothing, so there is nothing to compare"

    doc = DocBuilder(English(), TEXT).with_openmed(result).build()

    assert _spans(doc) == expected
