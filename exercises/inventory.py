"""Inventory exercises from the notebooks, refactored into pure functions."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

# Minimum stock per category used in the part 1 exercise.
DEFAULT_MINIMUMS: dict[str, int] = {"alimentos": 50, "limpeza": 30}


def _normalize(name: str) -> str:
    return name.strip().lower()


def stock_lookup(product: str, products: Sequence[str], stock: Sequence[int]) -> int | None:
    """Return the stock of a product, or ``None`` if it is not registered (part 2).

    >>> stock_lookup("mouse", ["tv", "mouse"], [100, 120])
    120
    >>> stock_lookup("radio", ["tv", "mouse"], [100, 120]) is None
    True

    Raises ``ValueError`` if ``products`` and ``stock`` have different lengths,
    instead of failing later with an ``IndexError`` (or silently returning the
    wrong quantity).
    """
    if len(products) != len(stock):
        raise ValueError("products and stock must have the same length")
    if product in products:
        return stock[products.index(product)]
    return None


def needs_restock(
    category: str,
    quantity: int,
    minimums: Mapping[str, int] | None = None,
) -> bool:
    """Tell whether an item is below the minimum stock of its category (part 1).

    Unknown categories never trigger a restock. Category names are
    case-insensitive and surrounding spaces are ignored, both in ``category``
    and in the keys of ``minimums``.

    >>> needs_restock("Alimentos", 10)
    True
    >>> needs_restock("bebidas", 5, {"Bebidas": 10})
    True
    """
    if quantity < 0:
        raise ValueError(f"quantity cannot be negative (got {quantity})")
    limits = DEFAULT_MINIMUMS if minimums is None else minimums
    normalized = {_normalize(name): value for name, value in limits.items()}
    minimum = normalized.get(_normalize(category))
    return minimum is not None and quantity < minimum


def items_below_minimum(
    products: Sequence[str],
    stock: Sequence[int],
    minimum: int,
) -> list[tuple[str, int]]:
    """Return ``(product, quantity)`` for every product below ``minimum`` (part 2, ``enumerate``).

    >>> items_below_minimum(["coca", "dolly", "matte"], [1200, 20, 50], 50)
    [('dolly', 20)]
    """
    if len(products) != len(stock):
        raise ValueError("products and stock must have the same length")
    return [
        (product, quantity)
        for product, quantity in zip(products, stock, strict=True)
        if quantity < minimum
    ]


def factories_below_minimum(
    factories: Sequence[str],
    stock_by_factory: Sequence[Sequence[int]],
    minimum: int,
) -> list[str]:
    """Return the factories that have at least one item below ``minimum`` (part 2).

    The original notebook printed a factory once for *each* item below the
    minimum; here every factory appears at most once, in the original order.

    >>> factories_below_minimum(["A", "B"], [[7, 500], [60, 70]], 50)
    ['A']
    """
    if len(factories) != len(stock_by_factory):
        raise ValueError("factories and stock_by_factory must have the same length")
    return [
        factory
        for factory, items in zip(factories, stock_by_factory, strict=True)
        if any(quantity < minimum for quantity in items)
    ]
