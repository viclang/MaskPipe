from . import (
    australia,
    canada,
    finland,
    germany,
    india,
    italy,
    korea,
    nigeria,
    nl,
    philippines,
    poland,
    singapore,
    south_africa,
    spain,
    sweden,
    thai,
    turkey,
    uk,
    us,
)
from .credit_card import CREDIT_CARD
from .crypto import CRYPTO
from .date import DATE
from .email import EMAIL
from .entity import Entity
from .iban import IBAN
from .ip import IPV4, IPV6
from .mac import MAC_ADDRESS
from .number import NUMBER
from .phone import PHONE_NUMBER
from .url import URL

GENERIC = [
    CREDIT_CARD,
    CRYPTO,
    DATE,
    EMAIL,
    IBAN,
    IPV4,
    IPV6,
    MAC_ADDRESS,
    NUMBER,
    PHONE_NUMBER,
    URL,
]

__all__ = [
    "CREDIT_CARD",
    "CRYPTO",
    "DATE",
    "EMAIL",
    "GENERIC",
    "IBAN",
    "IPV4",
    "IPV6",
    "MAC_ADDRESS",
    "NUMBER",
    "PHONE_NUMBER",
    "URL",
    "Entity",
    "australia",
    "finland",
    "india",
    "italy",
    "korea",
    "nigeria",
    "nl",
    "poland",
    "singapore",
    "spain",
    "thai",
    "uk",
    "us",
    "canada",
    "germany",
    "philippines",
    "sweden",
    "turkey",
    "south_africa",
]
