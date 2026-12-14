from __future__ import annotations

import itertools

import pytest  # type:ignore[import-untyped]
from spacy.lang.nl import Dutch
from spacy.tokens import Doc, Span

from maskpipe import Anonymizer


def ent(doc: Doc, start: int, end: int, label: str, score: float = 0.9) -> Span:
    span = Span(doc, start, end, label=label)
    span._.score = score
    return span


def test_an_entity_without_a_redactor_is_masked_as_its_label_in_capitals():
    nlp = Dutch()
    doc = nlp("Mijn naam is Anna de Vries")
    doc.ents = [ent(doc, 3, 6, "persoon")]
    anonymizer = Anonymizer(nlp)

    doc = anonymizer(doc)
    out: str = doc._.masked

    assert out == "Mijn naam is [PERSOON]"
    assert doc.ents[0].label_ == "persoon"
    assert doc.ents[0]._.replacement == "[PERSOON]"


def test_a_fixed_string_redactor_replaces_the_value():
    nlp = Dutch()
    doc = nlp("Contact foo@bar.com")
    doc.ents = [ent(doc, 1, 2, "email")]
    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"email": "[EMAIL]"})

    doc = anonymizer(doc)
    out: str = doc._.masked

    assert out == "Contact [EMAIL]"
    assert doc.ents[0]._.replacement == "[EMAIL]"


def test_a_generator_redactor_gives_each_value_its_own_replacement():
    nlp = Dutch()
    doc = nlp("Naam Anna en Piet")
    doc.ents = [ent(doc, 1, 2, "naam"), ent(doc, 3, 4, "naam")]
    counter = itertools.count(1)
    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"naam": lambda: f"NAAM-{next(counter)}"})

    doc = anonymizer(doc)

    assert doc._.masked == "Naam NAAM-1 en NAAM-2"


def test_a_transform_redactor_receives_the_original_value():
    nlp = Dutch()
    doc = nlp("Naam Clara")
    doc.ents = [ent(doc, 1, 2, "persoon")]

    def reverse(txt):
        return txt[::-1]

    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"persoon": reverse})

    doc = anonymizer(doc)
    out: str = doc._.masked

    assert out == "Naam aralC"


def test_a_failing_redactor_stops_processing_instead_of_leaking_the_value():
    nlp = Dutch()
    doc = nlp("XYZ")
    doc.ents = [ent(doc, 0, 1, "fail")]

    def _boom(_):
        raise RuntimeError("operator error")

    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"fail": _boom})
    with pytest.raises(RuntimeError, match="operator error"):
        anonymizer(doc)


def test_an_empty_redactor_removes_the_value():
    nlp = Dutch()
    doc = nlp("PIN 1234 ok")
    doc.ents = [ent(doc, 1, 2, "PIN")]
    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"PIN": ""})

    doc = anonymizer(doc)

    assert doc._.masked == "PIN ok"


def test_the_same_value_detected_twice_is_masked_once():
    nlp = Dutch()
    doc = nlp("123456789 is BSN")
    span1 = ent(doc, 0, 1, "BSN", score=0.9)
    span2 = ent(doc, 0, 1, "BSN", score=0.8)
    doc.spans["sc"] = [span1, span2]
    anonymizer = Anonymizer(nlp, style="span", spans_key="sc")
    anonymizer.add_redactors({"BSN": "[B]"})

    doc = anonymizer(doc)

    assert doc._.masked == "[B] is BSN"


def test_a_value_covering_the_whole_text_is_replaced_entirely():
    nlp = Dutch()
    words = ["Dit", "is", "een", "test"]
    doc = nlp("Dit is een test")
    doc.ents = [ent(doc, 0, len(words), "sentence")]
    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"sentence": "XXX"})

    doc = anonymizer(doc)
    out: str = doc._.masked

    assert out == "XXX"
    assert doc.ents[0]._.replacement == "XXX"


def test_the_spaces_around_a_masked_value_are_kept():
    nlp = Dutch()
    txt = "Start  123456789  End"
    doc = nlp(txt)
    doc.ents = [ent(doc, 2, 3, "BSN")]
    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"BSN": "X" * 9})

    doc = anonymizer(doc)
    out: str = doc._.masked

    assert out == "Start  XXXXXXXXX  End"


def test_after_clearing_the_redactors_values_are_masked_as_their_label():
    nlp = Dutch()
    anonymizer = Anonymizer(nlp)
    anonymizer.add_redactors({"label": "SECRET"})
    anonymizer.clear()
    doc = nlp("token")
    doc.ents = [ent(doc, 0, 1, "label")]

    doc = anonymizer(doc)

    assert doc._.masked == "[LABEL]"
