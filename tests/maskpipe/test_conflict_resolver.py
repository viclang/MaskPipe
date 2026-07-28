from spacy.lang.nl import Dutch
from spacy.tokens import Span


def span(doc, start: int, end: int, label: str, score: float = 0.6) -> Span:
    """Create a span with a score."""
    s = Span(doc, start, end, label=label)
    s._.score = score
    return s


def test_overlapping_spans_higher_score_wins():
    """Two overlapping spans — higher score wins, lower is dropped."""
    nlp = Dutch()
    nlp.add_pipe("conflict_resolver")
    doc = nlp.make_doc("Anna works at Acme")

    # PERSON covers tokens 0-2 (higher score), NAME covers 0-1 (lower score)
    # Using different boundaries avoids spaCy sharing extension storage for (doc, start, end)
    doc.spans["sc"] = [
        span(doc, 0, 2, "PERSON", score=0.9),
        span(doc, 0, 1, "NAME", score=0.7),
    ]
    doc = nlp(doc)

    assert len(doc.ents) == 1
    assert doc.ents[0].label_ == "PERSON"


def test_non_overlapping_spans_both_survive():
    """Two non-overlapping spans — both survive."""
    nlp = Dutch()
    nlp.add_pipe("conflict_resolver")
    doc = nlp.make_doc("Anna works at Acme")

    doc.spans["sc"] = [
        span(doc, 0, 1, "PERSON", score=0.8),
        span(doc, 3, 4, "ORG", score=0.8),
    ]
    doc = nlp(doc)

    assert len(doc.ents) == 2
    assert doc.ents[0].label_ == "PERSON"
    assert doc.ents[1].label_ == "ORG"


def test_span_below_threshold_dropped():
    """Span with score below threshold — dropped."""
    nlp = Dutch()
    resolver = nlp.add_pipe("conflict_resolver", config={"threshold": 0.5})
    doc = nlp.make_doc("Anna works")

    doc.spans["sc"] = [
        span(doc, 0, 1, "PERSON", score=0.3),
    ]
    doc = nlp(doc)

    assert len(doc.ents) == 0


def test_span_at_threshold_survives():
    """Span with score at threshold — survives."""
    nlp = Dutch()
    nlp.add_pipe("conflict_resolver", config={"threshold": 0.5})
    doc = nlp.make_doc("Anna works")

    doc.spans["sc"] = [
        span(doc, 0, 1, "PERSON", score=0.5),
    ]
    doc = nlp(doc)

    assert len(doc.ents) == 1
    assert doc.ents[0].label_ == "PERSON"


def test_empty_spans_key_produces_empty_ents():
    """Empty spans_key in doc.spans → doc.ents is empty."""
    nlp = Dutch()
    nlp.add_pipe("conflict_resolver")
    doc = nlp.make_doc("Anna works")

    doc.spans["sc"] = []
    doc = nlp(doc)

    assert len(doc.ents) == 0


def test_spans_key_not_present_produces_empty_ents():
    """spans_key not in doc.spans → doc.ents is empty."""
    nlp = Dutch()
    nlp.add_pipe("conflict_resolver")
    doc = nlp.make_doc("Anna works")

    # Don't set doc.spans["sc"] at all
    doc = nlp(doc)

    assert len(doc.ents) == 0


def test_adjacent_same_group_spans_merged():
    """Adjacent same-group spans — merged into one."""
    nlp = Dutch()
    nlp.add_pipe("conflict_resolver")
    doc = nlp.make_doc("Anna de Vries")

    # Two adjacent "name" group spans (both resolve to "name" group)
    doc.spans["sc"] = [
        span(doc, 0, 1, "first_name", score=0.8),
        span(doc, 1, 3, "last_name", score=0.8),
    ]
    doc = nlp(doc)

    # Should be merged into one span
    assert len(doc.ents) == 1
    # The merged span should span both original spans
    assert doc.ents[0].start == 0
    assert doc.ents[0].end == 3
