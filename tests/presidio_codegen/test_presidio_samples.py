"""Generated entities find what Presidio finds, on Presidio's own test samples.

``presidio_samples.json`` holds the sample texts of Presidio's recognizer tests, with
the matches the real Presidio recognizer returns for each (see
``tools/presidio_codegen/extract_samples.py``). The expectations come from Presidio,
not from the generator, and this test needs neither installed.

Scores are not compared: a match counts at any score, as Presidio's own tests count
weak matches. Known differences are listed in ``presidio_divergences.py``.
"""

import importlib
import json
from pathlib import Path

import pytest
from presidio_divergences import DIVERGENCES
from spacy.lang.en import English

from maskpipe import PipelineBuilder

_SAMPLES = json.loads(
    (Path(__file__).parent / "presidio_samples.json").read_text(encoding="utf-8")
)


def _entity(key: str):
    module, _, attribute = key.partition(":")
    return getattr(importlib.import_module(module), attribute)


def _cases():
    for key, entry in _SAMPLES["entities"].items():
        label = _entity(key).label
        for sample in entry["samples"]:
            expected = [
                (start, end, text) for start, end, text, _ in sample["expected"]
            ]
            reason = DIVERGENCES.get((label, sample["text"]))
            marks = [pytest.mark.xfail(strict=True, reason=reason)] if reason else []
            yield pytest.param(
                key,
                sample["text"],
                expected,
                id=f"{label}: {sample['text']}",
                marks=marks,
            )


@pytest.fixture(scope="module")
def pipeline_for():
    pipelines = {}

    def build(key: str):
        if key not in pipelines:
            nlp = English()
            nlp.add_pipe("recognizer")
            nlp.add_pipe("conflict_resolver", config={"threshold": 0.0})
            builder = PipelineBuilder(nlp, disable=["context_enhancer", "anonymizer"])
            builder.add_entities([_entity(key)])
            pipelines[key] = nlp
        return pipelines[key]

    return build


@pytest.mark.parametrize("key, text, expected", list(_cases()))
def test_a_generated_entity_finds_what_presidio_finds(
    pipeline_for, key, text, expected
):
    doc = pipeline_for(key)(text)

    found = sorted((span.start_char, span.end_char, span.text) for span in doc.ents)
    assert found == expected
