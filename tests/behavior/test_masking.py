"""Masking changes the sensitive values and nothing else."""

import pytest

from maskpipe.entities.nl import NL_BSN

from .helpers import assert_masks, build_pipeline


@pytest.fixture(scope="module")
def nlp():
    return build_pipeline([NL_BSN.replace(redactor="<bsn>")])


@pytest.mark.parametrize(
    "text, expected",
    [
        # nothing to mask: returned exactly as given
        ("Geen gegevens hier\n", "Geen gegevens hier\n"),
        ("Geen gegevens hier  ", "Geen gegevens hier  "),
        ("Geen gegevens hier\n\n", "Geen gegevens hier\n\n"),
        # masked value at the end: trailing whitespace is kept
        ("BSN 692015644\n", "BSN <bsn>\n"),
        ("BSN 692015644  ", "BSN <bsn>  "),
        ("BSN 692015644\n\n", "BSN <bsn>\n\n"),
        # masked value in the middle: line breaks and punctuation around it are kept
        ("BSN 692015644\nNaam onbekend\n", "BSN <bsn>\nNaam onbekend\n"),
        ("BSN: 692015644.\n", "BSN: <bsn>.\n"),
    ],
)
def test_only_the_sensitive_value_changes_including_whitespace(nlp, text, expected):
    assert_masks(nlp, text, expected)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("BSN 692015644", "BSN <bsn>"),
        # masked only because the keyword confirms it
        ("BSN 692.015.644", "BSN <bsn>"),
        ("Nummer 692.015.644", "Nummer 692.015.644"),
    ],
)
def test_processing_a_document_again_masks_it_the_same_way(nlp, text, expected):
    assert nlp(nlp(text))._.masked == expected
