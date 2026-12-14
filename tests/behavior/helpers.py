"""Building blocks shared by the behavior tests.

Behavior tests drive MaskPipe the way a user does (PipelineBuilder, nlp(text),
StructuredAnalyzer) and assert on what a user sees: the masked text, the
detected labels, and column classifications.

Test bodies stay one or two lines; the meaning lives in the parametrized rows.
"""

import spacy
from spacy.language import Language

import maskpipe  # noqa: F401  (registers pipeline factories and doc extensions)
from maskpipe import PipelineBuilder
from maskpipe.entities import Entity


def build_builder(entities: list[Entity], **builder_kwargs) -> PipelineBuilder:
    """A PipelineBuilder on the README setup, with the entities added.

    Uses the trained Dutch pipeline with its own NER disabled: entity context
    patterns need its lemmatizer and dependency parse.
    """
    builder = PipelineBuilder(
        spacy.load("nl_core_news_sm", disable=["ner"]), **builder_kwargs
    )
    builder.add_entities(entities)
    return builder


def build_pipeline(
    entities: list[Entity], *, threshold: float | None = None, **builder_kwargs
) -> Language:
    """A ready-to-use pipeline for the entities.

    `threshold` sets the minimum confidence for a detection to be masked.
    """
    nlp = build_builder(entities, **builder_kwargs).build()
    if threshold is not None:
        nlp.get_pipe("conflict_resolver").threshold = threshold
    return nlp


def assert_masks(nlp: Language, text: str, expected: str) -> None:
    actual = nlp(text)._.masked
    assert actual == expected, f"masking {text!r}"


def detected(nlp: Language, text: str) -> list[tuple[str, str]]:
    """The (text, label) pairs the pipeline will mask, in reading order."""
    return [(ent.text, ent.label_) for ent in nlp(text).ents]
