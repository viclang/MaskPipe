from spacy.lang.nl import Dutch
from spacy.tokens import Span
from maskpipe import StructuredAnalyzer


def span(doc, start: int, end: int, label: str, score: float = 0.6) -> Span:
    """Create a span with a score."""
    s = Span(doc, start, end, label=label)
    s._.score = score
    return s


def test_uses_doc_ents_when_populated():
    """Uses doc.ents when populated (primary path)."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp)
    doc = nlp.make_doc("Anna")

    # Put entities in doc.ents
    doc.ents = [span(doc, 0, 1, "PERSON", score=0.8)]

    labels, entities = analyzer._process_doc(doc)

    assert "PERSON" in labels
    assert len(entities) == 1
    assert entities[0]["label"] == "PERSON"
    assert entities[0]["score"] == 0.8


def test_falls_back_to_doc_spans_when_ents_empty():
    """Falls back to doc.spans[spans_key] when doc.ents is empty (ADR-0012)."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp)
    doc = nlp.make_doc("Anna")

    # Leave doc.ents empty, populate doc.spans
    doc.ents = []
    doc.spans["sc"] = [span(doc, 0, 1, "PERSON", score=0.8)]

    labels, entities = analyzer._process_doc(doc)

    assert "PERSON" in labels
    assert len(entities) == 1
    assert entities[0]["label"] == "PERSON"


def test_unscored_span_returns_zero():
    """A span with no score set returns 0.0 — default_score only fires when the
    score extension is absent entirely (external NER models that never imported maskpipe)."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp, default_score=0.6)
    doc = nlp.make_doc("Anna")

    unscored_span = Span(doc, 0, 1, label="PERSON")
    doc.ents = [unscored_span]

    _, entities = analyzer._process_doc(doc)

    assert entities[0]["score"] == 0.0


def test_returns_empty_when_no_entities():
    """Returns empty result when no entities present."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp)
    doc = nlp.make_doc("Anna")

    doc.ents = []
    doc.spans["sc"] = []

    labels, entities = analyzer._process_doc(doc)

    assert len(labels) == 0
    assert len(entities) == 0


def test_label_mapping_applied_by_doc_builder():
    """label_mapping is applied by DocBuilder before docs reach _process_doc,
    so _process_doc sees already-mapped labels on the spans."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp, label_mapping={"PERSON": "persoon"})
    doc = nlp.make_doc("Anna")

    # Simulate what DocBuilder produces: span already carries the mapped label
    doc.ents = [span(doc, 0, 1, "persoon", score=0.8)]

    labels, entities = analyzer._process_doc(doc)

    assert "persoon" in labels
    assert entities[0]["label"] == "persoon"


def test_multiple_entities_same_label():
    """Multiple entities with same label — all contribute to stats."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp)
    doc = nlp.make_doc("Anna and Bob")

    doc.ents = [
        span(doc, 0, 1, "PERSON", score=0.8),
        span(doc, 2, 3, "PERSON", score=0.9),
    ]

    labels, entities = analyzer._process_doc(doc)

    assert len(entities) == 2
    assert all(e["label"] == "PERSON" for e in entities)
    assert entities[0]["score"] == 0.8
    assert entities[1]["score"] == 0.9


def test_fallback_applies_spans_filter():
    """Fallback path applies spans_filter to resolve overlapping spans."""
    nlp = Dutch()
    analyzer = StructuredAnalyzer(nlp)
    doc = nlp.make_doc("Anna works")

    # PERSON covers 0-2 (higher score), NAME covers 0-1 (lower score) — different boundaries
    # so each span has its own extension storage slot
    doc.ents = []
    doc.spans["sc"] = [
        span(doc, 0, 2, "PERSON", score=0.9),
        span(doc, 0, 1, "NAME", score=0.7),
    ]

    labels, entities = analyzer._process_doc(doc)

    # Filter should drop the lower-scoring overlapping span
    assert len(entities) == 1
    assert entities[0]["label"] == "PERSON"
