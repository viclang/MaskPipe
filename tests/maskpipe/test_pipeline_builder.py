from spacy.lang.nl import Dutch

from maskpipe import PipelineBuilder
from maskpipe.entities import Entity


def test_pipeline_detects_and_redacts_entity():
    nlp = Dutch()
    builder = PipelineBuilder(nlp)
    builder.add_entities([
        Entity(label="persoon", patterns=[{"pattern": "Anna de Vries"}], redactor="[PERSOON]"),
    ])
    nlp = builder.build()

    doc = nlp("Mijn naam is Anna de Vries.")

    assert doc.ents[0].label_ == "persoon"
    assert doc._.masked == "Mijn naam is [PERSOON]."


def test_label_mapping_remaps_entity_label():
    nlp = Dutch()
    builder = PipelineBuilder(nlp, label_mapping={"persoon": "PERSON"})
    builder.add_entities([
        Entity(label="persoon", patterns=[{"pattern": "Anna de Vries"}], redactor="[PERSON]"),
    ])
    nlp = builder.build()

    doc = nlp("Mijn naam is Anna de Vries.")

    assert doc.ents[0].label_ == "PERSON"
    assert doc._.masked == "Mijn naam is [PERSON]."


def test_disable_excludes_component_from_pipeline():
    nlp = Dutch()
    PipelineBuilder(nlp, disable=["context_enhancer"])

    assert "context_enhancer" not in nlp.pipe_names
    assert nlp.pipe_names == ["recognizer", "conflict_resolver", "anonymizer"]


def test_validator_rejects_invalid_span():
    nlp = Dutch()
    builder = PipelineBuilder(nlp)
    builder.add_entities([
        Entity(
            label="bsn",
            patterns=[{"pattern": [{"TEXT": {"REGEX": r"^\d{9}$"}}]}],
            validator=lambda span: not span.text.startswith("1"),
        ),
    ])
    nlp = builder.build()

    doc = nlp("Mijn BSN is 123456789")

    assert len(doc.ents) == 0


def test_context_pattern_boosts_score_above_threshold():
    nlp = Dutch()
    builder = PipelineBuilder(nlp)
    builder.add_entities([
        Entity(
            label="persoon",
            patterns=[{"pattern": "Anna de Vries", "score": 0.3}],
            context_patterns=[{"pattern": [{"LOWER": "collega"}]}],
        ),
    ])
    nlp = builder.build()

    doc = nlp("Mijn collega Anna de Vries werkt hier.")

    assert len(doc.ents) == 1
    assert doc.ents[0].text == "Anna de Vries"


def test_disabling_context_enhancer_prevents_score_boost():
    nlp = Dutch()
    builder = PipelineBuilder(nlp, disable=["context_enhancer"])
    builder.add_entities([
        Entity(
            label="persoon",
            patterns=[{"pattern": "Anna de Vries", "score": 0.3}],
            context_patterns=[{"pattern": [{"LOWER": "collega"}]}],
        ),
    ])
    nlp = builder.build()

    doc = nlp("Mijn collega Anna de Vries werkt hier.")

    assert len(doc.ents) == 0


def test_repeated_construction_does_not_duplicate_components():
    nlp = Dutch()
    PipelineBuilder(nlp)
    PipelineBuilder(nlp)

    assert nlp.pipe_names == ["recognizer", "context_enhancer", "conflict_resolver", "anonymizer"]
