"""Context words change what gets masked (ADR-0006)."""

import pytest

from maskpipe import DocBuilder
from maskpipe.entities import DATE, EMAIL
from maskpipe.entities.nl import NL_BSN

from .helpers import assert_masks, build_pipeline

# A BSN written with dots is a weak format (score 0.4): below the default
# threshold (0.5) on its own, above it once a keyword adds the boost (0.35).
DOTTED_BSN = "692.015.644"


@pytest.fixture(scope="module")
def nlp():
    return build_pipeline([NL_BSN, EMAIL, DATE])


@pytest.mark.parametrize(
    "text, expected",
    [
        # no keyword: not masked
        (f"Nummer {DOTTED_BSN}", f"Nummer {DOTTED_BSN}"),
        # a keyword right before it: masked
        (f"BSN {DOTTED_BSN}", "BSN [BSN]"),
        # any case, spelling or split of the keyword
        (f"bsn {DOTTED_BSN}", "bsn [BSN]"),
        (f"BURGERSERVICENUMMER {DOTTED_BSN}", "BURGERSERVICENUMMER [BSN]"),
        (f"burger-service-nummer {DOTTED_BSN}", "burger-service-nummer [BSN]"),
        (f"Burger service nummer {DOTTED_BSN}", "Burger service nummer [BSN]"),
        # a keyword far away in another clause: not masked
        (
            f"Mijn BSN heb ik niet bij me, maar mijn klantnummer bij de bank is "
            f"{DOTTED_BSN}",
            f"Mijn BSN heb ik niet bij me, maar mijn klantnummer bij de bank is "
            f"{DOTTED_BSN}",
        ),
        # a keyword of another type does not confirm a BSN
        (f"Email {DOTTED_BSN}", f"Email {DOTTED_BSN}"),
    ],
)
def test_a_weak_bsn_is_masked_only_when_a_bsn_keyword_confirms_it(nlp, text, expected):
    assert_masks(nlp, text, expected)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Geboortedatum: 12-03-1985", "Geboortedatum: [DATE_OF_BIRTH]"),
        ("Geboren op 12-03-1985", "Geboren op [DATE_OF_BIRTH]"),
        ("Datum: 12-03-1985", "Datum: [DATE]"),
    ],
)
def test_a_date_with_birth_context_is_masked_as_a_date_of_birth(nlp, text, expected):
    assert_masks(nlp, text, expected)


@pytest.mark.parametrize(
    "context_words, expected",
    [
        (["bsn"], "[BSN]"),
        ([], DOTTED_BSN),
    ],
)
def test_context_words_from_outside_the_text_confirm_a_match(
    nlp, context_words, expected
):
    doc = DocBuilder(nlp, DOTTED_BSN).with_context_words(context_words).build()

    assert nlp(doc)._.masked == expected


def test_a_value_is_boosted_once_however_many_keywords_surround_it(nlp):
    doc = nlp(f"BSN burgerservicenummer {DOTTED_BSN}")

    assert [ent._.score for ent in doc.ents] == [pytest.approx(0.4 + 0.35)]


@pytest.mark.parametrize(
    "model_score, boosted_score",
    [
        (0.5, 0.85),  # model score plus the boost
        (0.8, 1.0),  # never above 1.0
        (0.01, 0.4),  # never below the floor once confirmed
    ],
)
def test_a_confirmed_model_detection_gets_the_boost_within_bounds(
    model_score, boosted_score
):
    # An external model found the BSN; MaskPipe only supplies the context rules.
    context_only = NL_BSN.replace(patterns=None, validator=None)
    nlp = build_pipeline([context_only], threshold=0.3)
    doc = (
        DocBuilder(nlp, f"BSN {DOTTED_BSN}")
        .with_entities([{"start": 4, "end": 15, "label": "BSN", "score": model_score}])
        .build()
    )

    assert [ent._.score for ent in nlp(doc).ents] == [pytest.approx(boosted_score)]


def test_context_matching_does_not_change_the_lemmas_of_the_text(nlp):
    text = f"Burgerservicenummer {DOTTED_BSN}"
    with nlp.select_pipes(disable=["context_enhancer"]):
        lemmas_without_context = [token.lemma_ for token in nlp(text)]

    assert [token.lemma_ for token in nlp(text)] == lemmas_without_context
