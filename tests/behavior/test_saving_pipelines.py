"""A saved pipeline, loaded again, masks exactly like the original."""

import pytest
import spacy
from spacy.util import load_model_from_config

from maskpipe.entities import CREDIT_CARD, EMAIL
from maskpipe.entities.nl import NL_BSN

from .helpers import build_pipeline


def keep_last_three(value: str) -> str:
    return "*" * (len(value) - 3) + value[-3:]


def card_placeholder() -> str:
    return "<kaart>"


@pytest.fixture(scope="module")
def original():
    nlp = build_pipeline(
        [
            NL_BSN.replace(redactor=keep_last_three),
            CREDIT_CARD.replace(redactor=card_placeholder),
            EMAIL,
        ]
    )
    nlp.get_pipe("anonymizer").add_redactors({"EMAIL": "<email>"})
    return nlp


@pytest.fixture(scope="module", params=["disk", "bytes"])
def reloaded(request, original, tmp_path_factory):
    if request.param == "disk":
        path = tmp_path_factory.mktemp("pipeline")
        original.to_disk(path)
        return spacy.load(path)
    return load_model_from_config(original.config, auto_fill=True).from_bytes(
        original.to_bytes()
    )


@pytest.mark.parametrize(
    "text, expected",
    [
        # recognizer patterns and the entity's own redactor
        ("Mijn BSN is 692015644.", "Mijn BSN is ******644."),
        # validators: a number failing the elf-proef stays untouched
        ("Ordernummer 123456789.", "Ordernummer 123456789."),
        # context: a keyword confirms a weak format ...
        ("Burgerservicenummer 692.015.644", "Burgerservicenummer ********644"),
        # ... which is not masked on its own
        ("Nummer 692.015.644", "Nummer 692.015.644"),
        # a redactor that generates its replacement
        ("Betaald met 4111111111111111", "Betaald met <kaart>"),
        # a redactor added at runtime
        ("Mail anna@example.com", "Mail <email>"),
    ],
)
def test_a_reloaded_pipeline_masks_like_the_original(
    original, reloaded, text, expected
):
    assert original(text)._.masked == expected  # the example itself is right
    assert reloaded(text)._.masked == expected
