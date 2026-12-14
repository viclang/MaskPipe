"""Each model's native output becomes scored spans (fake output; real models in
test_doc_builder_adapters_integration.py)."""

from spacy.lang.en import English

from maskpipe.doc_builder import DocBuilder

TEXT = "John lives in Amsterdam"


def _nlp():
    return English()


def test_hugging_face_output_becomes_a_scored_span():
    entities = [{"start": 0, "end": 4, "entity_group": "PERSON", "score": 0.85}]
    doc = DocBuilder(_nlp(), TEXT).with_transformers(entities).build()
    assert len(doc.spans["sc"]) == 1
    span = doc.spans["sc"][0]
    assert span.text == "John"
    assert span.label_ == "PERSON"
    assert span._.score == 0.85


def test_gliner2_confidence_is_used_as_the_score():
    result = {"PERSON": {"start": 0, "end": 4, "text": "John", "confidence": 0.88}}
    doc = DocBuilder(_nlp(), TEXT).with_gliner2(result).build()
    assert len(doc.spans["sc"]) == 1
    span = doc.spans["sc"][0]
    assert span.text == "John"
    assert span.label_ == "PERSON"
    assert span._.score == 0.88


def test_an_openmed_prediction_result_becomes_a_span_scored_by_its_confidence():
    class FakePredictionResult:
        def to_dict(self):
            return {
                "entities": [
                    {"start": 0, "end": 4, "label": "PERSON", "confidence": 0.75}
                ]
            }

    doc = DocBuilder(_nlp(), TEXT).with_openmed(FakePredictionResult()).build()
    assert len(doc.spans["sc"]) == 1
    span = doc.spans["sc"][0]
    assert span.text == "John"
    assert span.label_ == "PERSON"
    assert span._.score == 0.75


def test_each_text_in_a_hugging_face_batch_gets_its_own_entities():
    texts = ["John lives here", "Amsterdam is nice"]
    entities_list = [
        [{"start": 0, "end": 4, "entity_group": "PERSON", "score": 0.9}],
        [{"start": 0, "end": 9, "entity_group": "GPE", "score": 0.8}],
    ]
    docs = list(DocBuilder.build_batch_transformers(_nlp(), texts, entities_list))
    assert docs[0].spans["sc"][0].label_ == "PERSON"
    assert docs[1].spans["sc"][0].label_ == "GPE"


def test_each_text_in_a_gliner2_batch_gets_its_own_entities():
    texts = ["John lives here", "Amsterdam is nice"]
    entities_list = [
        {"PERSON": {"start": 0, "end": 4, "text": "John", "confidence": 0.9}},
        {"GPE": {"start": 0, "end": 9, "text": "Amsterdam", "confidence": 0.8}},
    ]
    docs = list(DocBuilder.build_batch_gliner2(_nlp(), texts, entities_list))
    assert docs[0].spans["sc"][0].label_ == "PERSON"
    assert docs[1].spans["sc"][0].label_ == "GPE"


def test_gliner_output_becomes_a_scored_span():
    entities = [{"start": 0, "end": 4, "text": "John", "label": "PERSON", "score": 0.9}]
    doc = DocBuilder(_nlp(), TEXT).with_gliner(entities).build()
    assert len(doc.spans["sc"]) == 1
    span = doc.spans["sc"][0]
    assert span.text == "John"
    assert span.label_ == "PERSON"
    assert span._.score == 0.9
