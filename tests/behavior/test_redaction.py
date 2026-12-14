"""Which redactor is applied (ADR-0002): whatever was set last wins."""

import pytest

from maskpipe.entities.nl import NL_BSN

from .helpers import assert_masks, build_builder

# The entity's default and the runtime override must both differ from the
# built-in fallback "[BSN]", or a lost redactor would go unnoticed.
BSN_WITH_DEFAULT = NL_BSN.replace(redactor="<bsn>")


def set_override(builder):
    builder.build().get_pipe("anonymizer").add_redactors({"BSN": "XXX"})


def add_entity_again(builder):
    builder.add_entities([BSN_WITH_DEFAULT])


@pytest.mark.parametrize(
    "steps, expected",
    [
        ([], "BSN <bsn>"),
        ([set_override], "BSN XXX"),
        ([set_override, add_entity_again], "BSN <bsn>"),
        ([set_override, add_entity_again, set_override], "BSN XXX"),
    ],
    ids=[
        "entity default",
        "runtime override",
        "entity added again after override",
        "override again",
    ],
)
def test_the_redactor_set_last_wins(steps, expected):
    builder = build_builder([BSN_WITH_DEFAULT])
    for step in steps:
        step(builder)

    assert_masks(builder.build(), "BSN 692015644", expected)
