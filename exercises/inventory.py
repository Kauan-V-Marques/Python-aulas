"""Inventory exercises from the notebooks, refactored into pure functions."""

from __future__ import annotations

from collections.abc import Sequence

# Minimum stock per category used in the part 1 exercise.
DEFAULT_MINIMUMS: dict[str, int] = {"alimentos": 50, "limpeza": 30}


def stock_lookup(product: str, products: Sequence[str], stock: Sequence[int]) -> int | None:
    """Return the stock of a product, or ``None`` if it is not registered (part 2)."""
    if product in products:
        return stock[products.index(product)]
    return None


def needs_restock(
    category: str,
    quantity: int,
    minimums: dict[str, int] | None = None,
) -> bool:
    """Tell whether an item is below the minimum stock of its category (part 1).

    Unknown categories never trigger a restock. Category names are
    case-insensitive.
    """
    limits = DEFAULT_MINIMUMS if minimums is None else minimums
    minimum = limits.get(category.strip().lower())
    return minimum is not None and quantity < minimum


def factories_below_minimum(
    factories: Sequence[str],
    stock_by_factory: Sequence[Sequence[int]],
    minimum: int,
) -> list[str]:
    """Return the factories that have at least one item below ``minimum`` (part 2).

    The original notebook printed a factory once for *each* item below the
    minimum; here every factory appears at most once, in the original order.
    """
    if len(factories) != len(stock_by_factory):
        raise ValueError("factories and stock_by_factory must have the same length")
    return [
        factory
        for factory, items in zip(factories, stock_by_factory, strict=True)
        if any(quantity < minimum for quantity in items)
    ]
