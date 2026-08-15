import pytest

from maskpipe import EntityMapper, GLINER2_MAPPER, GLINER_MAPPER, HF_NER_MAPPER


def test_maps_flat_entities_to_canonical_format():
    result = [
        {"start": 8, "end": 16, "label": "person", "score": 0.95},
        {"start": 24, "end": 40, "label": "email", "score": 0.99},
    ]

    entities = GLINER_MAPPER.map(result)

    assert entities == [
        {"start": 8, "end": 16, "label": "person", "score": 0.95},
        {"start": 24, "end": 40, "label": "email", "score": 0.99},
    ]


def test_label_fallback_used_when_primary_missing():
    result = [
        {"start": 0, "end": 8, "entity_group": "PER", "score": 0.99},
        {"start": 20, "end": 33, "entity": "EMAIL", "score": 0.97},
    ]

    entities = HF_NER_MAPPER.map(result)

    assert entities[0]["label"] == "PER"
    assert entities[1]["label"] == "EMAIL"


def test_missing_label_raises_key_error():
    mapper = EntityMapper(label="entity_group", label_fallback="entity")
    result = [{"start": 0, "end": 5, "score": 0.9}]

    with pytest.raises(KeyError, match="entity"):
        mapper.map(result)


def test_default_score_used_when_score_missing():
    mapper = EntityMapper()
    result = [{"start": 0, "end": 5, "label": "person"}]

    entities = mapper.map(result, default_score=0.42)

    assert entities[0]["score"] == 0.42


def test_unwraps_entities_key_wrapper():
    mapper = EntityMapper()
    result = {"entities": [{"start": 0, "end": 5, "label": "person", "score": 0.8}]}

    entities = mapper.map(result)

    assert entities == [{"start": 0, "end": 5, "label": "person", "score": 0.8}]


def test_gliner2_flattens_nested_single_entity_per_label():
    result = {"person": {"start": 8, "end": 16, "confidence": 0.92}}

    entities = GLINER2_MAPPER.map(result)

    assert entities == [{"start": 8, "end": 16, "label": "person", "score": 0.92}]


def test_gliner2_flattens_nested_list_of_entities_per_label():
    result = {
        "person": [
            {"start": 8, "end": 16, "confidence": 0.92},
            {"start": 40, "end": 48, "confidence": 0.88},
        ]
    }

    entities = GLINER2_MAPPER.map(result)

    assert entities == [
        {"start": 8, "end": 16, "label": "person", "score": 0.92},
        {"start": 40, "end": 48, "label": "person", "score": 0.88},
    ]
