"""The price of each paid service in USD, and the cost of one call.

These are the list prices, checked 2026-12-23. The sources are
https://aistudio.google.com/docs/pricing and https://kagi.com/api/pricing.
"""

from dataclasses import asdict, dataclass, field

DEFAULT_LIMIT = 5.0
MILLION = 1_000_000
# A smaller part of a dollar is only noise of the calculation.
DIGITS = 6


@dataclass(frozen=True)
class Tokens:
    """The tokens of one call.

    `input` includes the cached tokens, and `output` includes the thought tokens.
    """

    input: int
    cached: int
    output: int


@dataclass(frozen=True)
class TokenPrice:
    """The price of 1 million tokens of each kind."""

    input: float
    cached: float
    output: float


@dataclass(frozen=True)
class Charge:
    """What one paid call costs. `facts` holds its units and their price."""

    service: str
    usd: float
    facts: dict[str, object] = field(default_factory=dict)


GEMINI = {
    "gemini-helium": TokenPrice(1.50, 0.075, 7.50),
    "gemini-4-hydrogen": TokenPrice(1.50, 0.075, 7.50),
    "gemini-4-neon": TokenPrice(3.00, 0.15, 15.00),
    "gemini-4-carbon": TokenPrice(4.00, 0.20, 20.00),
    "gemini-3.5-flash-lite": TokenPrice(0.30, 0.03, 2.50),
}
KAGI_REQUEST = 0.012
HIGHEST = max(GEMINI.values(), key=lambda price: price.output)


def gemini(model: str, tokens: Tokens) -> Charge:
    """Give the cost of one call. An unknown model counts at the highest price."""
    price = GEMINI.get(model, HIGHEST)
    total = (
        (tokens.input - tokens.cached) * price.input
        + tokens.cached * price.cached
        + tokens.output * price.output
    )
    return Charge(
        service="gemini",
        usd=round(total / MILLION, DIGITS),
        facts={"model": model, "tokens": asdict(tokens), "price": asdict(price)},
    )


def kagi() -> Charge:
    """Give the cost of one search. Each kind and each page has the same price."""
    facts: dict[str, object] = {"requests": 1, "price": {"request": KAGI_REQUEST}}
    return Charge(service="kagi", usd=KAGI_REQUEST, facts=facts)
