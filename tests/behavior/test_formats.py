"""Each built-in type masks its real formats and leaves look-alikes alone.

Valid values are published test values (card-network test numbers, the IBAN
registry examples, Bitcoin's genesis and BIP-173 addresses), so the expected
outcome comes from outside MaskPipe. Look-alikes carry a confirming keyword,
so a rejection comes from the validator and not from the threshold.
"""

import pytest

from maskpipe.entities import (
    CREDIT_CARD,
    CRYPTO,
    IBAN,
    IPV4,
    IPV6,
    MAC_ADDRESS,
    PHONE_NUMBER,
)

from .helpers import build_pipeline


def known_gap(reason: str):
    return pytest.mark.xfail(strict=True, reason=reason)


@pytest.fixture(scope="module")
def pipeline_for():
    pipelines = {}

    def get(entity):
        if entity.label not in pipelines:
            pipelines[entity.label] = build_pipeline([entity])
        return pipelines[entity.label]

    return get


@pytest.mark.parametrize(
    "entity, text, expected",
    [
        # Phone numbers are a weak match (phonenumbers can't tell a phone
        # number from an order number), so they are masked with phone context.
        (PHONE_NUMBER, "Telefoon: 0612345678", "Telefoon: [PHONE_NUMBER]"),
        (
            PHONE_NUMBER,
            "Mijn telefoonnummer is +31 6 12345678",
            "Mijn telefoonnummer is [PHONE_NUMBER]",
        ),
        (PHONE_NUMBER, "Bel me op 020 123 4567", "Bel me op [PHONE_NUMBER]"),
        (PHONE_NUMBER, "Bellen naar 06-12345678", "Bellen naar [PHONE_NUMBER]"),
        (PHONE_NUMBER, "Telefoon: 1234", "Telefoon: 1234"),
        # Bitcoin: P2PKH, P2SH and Bech32; one character off fails the checksum
        (
            CRYPTO,
            "Wallet 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
            "Wallet [CRYPTO]",
        ),
        (
            CRYPTO,
            "Wallet 3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy",
            "Wallet [CRYPTO]",
        ),
        (
            CRYPTO,
            "Wallet bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4",
            "Wallet [CRYPTO]",
        ),
        (
            CRYPTO,
            "Wallet 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb",
            "Wallet 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb",
        ),
        (
            CRYPTO,
            "Wallet bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",
            "Wallet bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",
        ),
        # Credit cards: Visa, Mastercard, Amex test numbers; Luhn-invalid look-alike
        (CREDIT_CARD, "Creditcard 4111111111111111", "Creditcard [CREDIT_CARD]"),
        (CREDIT_CARD, "Creditcard 5555555555554444", "Creditcard [CREDIT_CARD]"),
        (CREDIT_CARD, "Creditcard 378282246310005", "Creditcard [CREDIT_CARD]"),
        (CREDIT_CARD, "Creditcard 4111-1111-1111-1111", "Creditcard [CREDIT_CARD]"),
        (CREDIT_CARD, "Creditcard 4111111111111112", "Creditcard 4111111111111112"),
        # ... and written in groups separated by spaces
        (
            CREDIT_CARD,
            "Betaald met 4111 1111 1111 1111 op vrijdag",
            "Betaald met [CREDIT_CARD] op vrijdag",
        ),
        (CREDIT_CARD, "Creditcard 3782 822463 10005", "Creditcard [CREDIT_CARD]"),
        (
            CREDIT_CARD,
            "Creditcard 4111 1111 1111 1112",
            "Creditcard 4111 1111 1111 1112",
        ),
        # IBAN: registry examples; a wrong check digit is rejected
        (IBAN, "IBAN NL91ABNA0417164300", "IBAN [IBAN]"),
        (IBAN, "IBAN DE89370400440532013000", "IBAN [IBAN]"),
        (IBAN, "IBAN NL91ABNA0417164301", "IBAN NL91ABNA0417164301"),
        # ... and printed in groups of four
        (
            IBAN,
            "Maak over naar NL91 ABNA 0417 1643 00 voor vrijdag",
            "Maak over naar [IBAN] voor vrijdag",
        ),
        (IBAN, "IBAN DE89 3704 0044 0532 0130 00", "IBAN [IBAN]"),
        # no short tail group: "voor" is four letters but not part of the IBAN
        (IBAN, "IBAN BE68 5390 0754 7034 voor vrijdag", "IBAN [IBAN] voor vrijdag"),
        (IBAN, "IBAN NL91 ABNA 0417 1643 01", "IBAN NL91 ABNA 0417 1643 01"),
        # IP addresses
        (IPV4, "Server 192.168.1.10", "Server [IPV4]"),
        (IPV4, "Server 256.1.1.1", "Server 256.1.1.1"),
        (
            IPV6,
            "Server 2001:0db8:85a3:0000:0000:8a2e:0370:7334",
            "Server [IPV6]",
        ),
        pytest.param(
            IPV6,
            "Server 2001:db8::1",
            "Server [IPV6]",
            marks=known_gap("the pattern only matches all eight groups written out"),
        ),
        # MAC addresses: three notations; broadcast and mixed separators rejected
        (MAC_ADDRESS, "MAC 00:1A:2B:3C:4D:5E", "MAC [MAC_ADDRESS]"),
        (MAC_ADDRESS, "MAC 00-1A-2B-3C-4D-5E", "MAC [MAC_ADDRESS]"),
        (MAC_ADDRESS, "MAC 001A.2B3C.4D5E", "MAC [MAC_ADDRESS]"),
        (MAC_ADDRESS, "MAC DE-AD-BE-EF-CA-FE", "MAC [MAC_ADDRESS]"),
        # colon groups the tokenizer splits in irregular pieces
        (MAC_ADDRESS, "MAC DE:AD:BE:EF:CA:FE.", "MAC [MAC_ADDRESS]."),
        (MAC_ADDRESS, "MAC AA:BB:1C:DD:EE:FF", "MAC [MAC_ADDRESS]"),
        (MAC_ADDRESS, "MAC a1:b2:cc:dd:ee:ff", "MAC [MAC_ADDRESS]"),
        (MAC_ADDRESS, "MAC DE:AD:BE:EF:CA", "MAC DE:AD:BE:EF:CA"),
        (MAC_ADDRESS, "MAC FF-FF-FF-FF-FF-FF", "MAC FF-FF-FF-FF-FF-FF"),
        (MAC_ADDRESS, "MAC 00:00:00:00:00:00", "MAC 00:00:00:00:00:00"),
        (MAC_ADDRESS, "MAC 00:1A-2B:3C:4D:5E", "MAC 00:1A-2B:3C:4D:5E"),
    ],
    ids=lambda value: value.label if hasattr(value, "label") else None,
)
def test_real_formats_are_masked_and_look_alikes_are_not(
    pipeline_for, entity, text, expected
):
    assert pipeline_for(entity)(text)._.masked == expected
