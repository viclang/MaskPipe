from spacy.lang.nl import Dutch


def test_a_pattern_without_a_score_gets_the_recognizers_default_score():
    nlp = Dutch()
    default_score = 0.8
    pattern_score = 0.9
    recognizer = nlp.add_pipe("recognizer", config={"default_score": default_score})
    recognizer.add_patterns(
        [
            {"label": "persoon", "pattern": "Anna de Vries"},
            {"label": "organisatie", "pattern": "Acme Corp.", "score": pattern_score},
        ]
    )

    doc = nlp("Mijn naam is Anna de Vries en ik werk bij Acme Corp.")

    assert doc.spans["sc"][0]._.score == default_score
    assert doc.spans["sc"][1]._.score == pattern_score


def test_a_match_carries_the_id_of_its_pattern():
    nlp = Dutch()
    recognizer = nlp.add_pipe("recognizer")

    recognizer.add_patterns(
        [
            {"label": "persoon", "pattern": "Anna de Vries", "id": "anna"},
        ]
    )

    doc = nlp("Mijn naam is Anna de Vries.")

    assert doc.spans["sc"][0].id_ == "anna"


def test_matches_become_doc_entities_when_annotate_ents_is_on():
    nlp = Dutch()
    pattern = "Anna de Vries"
    label = "persoon"
    recognizer = nlp.add_pipe("recognizer", config={"annotate_ents": True})
    recognizer.add_patterns(
        [
            {"label": "persoon", "pattern": pattern},
        ]
    )

    doc = nlp("Mijn naam is Anna de Vries.")

    assert len(doc.ents) == 1
    assert doc.ents[0].label_ == label
    assert doc.ents[0].text == pattern


def test_a_pattern_score_above_one_is_capped_at_one():
    nlp = Dutch()
    recognizer = nlp.add_pipe("recognizer")
    recognizer.add_patterns(
        [
            {"label": "persoon", "pattern": "Anna de Vries", "score": 2.0},
        ]
    )

    doc = nlp("Mijn naam is Anna de Vries en ik werk bij Acme Corp.")

    assert [span._.score for span in doc.spans["sc"]] == [1.0]


def test_the_more_confident_pattern_wins_on_the_same_text():
    nlp = Dutch()
    recognizer = nlp.add_pipe("recognizer")
    recognizer.add_patterns(
        [
            {"label": "persoon", "pattern": "Anna de Vries", "score": 0.9},
            {"label": "persoon", "pattern": "Anna de Vries", "score": 0.8},
        ]
    )

    doc = nlp("Mijn naam is Anna de Vries en ik werk bij Acme Corp.")

    assert len(doc.spans["sc"]) == 1
    assert doc.spans["sc"][0]._.score == 0.9
