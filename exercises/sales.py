"""Sales exercises from the notebooks, refactored into pure functions.

Each function mirrors an exercise from ``parte-1`` or ``parte-2`` but returns
values instead of printing, so the logic can be reused and unit tested.
"""

from __future__ import annotations

from collections.abc import Sequence


def tiered_bonus(sales: float, target: float) -> float:
    """Return the bonus for a salesperson (part 1, ``if/elif/else``).

    - below the target: no bonus
    - more than twice the target: 7% of sales
    - otherwise: 3% of sales
    """
    if sales < target:
        return 0.0
    if sales > 2 * target:
        return round(0.07 * sales, 2)
    return round(0.03 * sales, 2)


def flat_bonus(sales: Sequence[float], target: float, rate: float = 0.10) -> list[float]:
    """Return the bonus of each employee who reached the target (part 1).

    Replaces the three copy-pasted ``if`` blocks of the notebook with a loop.
    Employees below the target get ``0.0``.
    """
    return [round(value * rate, 2) if value >= target else 0.0 for value in sales]


def count_above_target(sales: Sequence[float], target: float) -> int:
    """Count how many values reached the target (part 2, ``for`` loop)."""
    return sum(1 for value in sales if value >= target)


def best_and_worst_month(months: Sequence[str], sales: Sequence[float]) -> tuple[str, str]:
    """Return the best and the worst month by sales (part 2, ``max``/``min``)."""
    if len(months) != len(sales) or not sales:
        raise ValueError("months and sales must be non-empty and have the same length")
    best = sales.index(max(sales))
    worst = sales.index(min(sales))
    return months[best], months[worst]


def year_over_year_growth(
    products: Sequence[str],
    previous: Sequence[float],
    current: Sequence[float],
) -> dict[str, float]:
    """Return the growth rate of every product that sold more this year (part 2).

    Growth is ``current / previous - 1``, e.g. ``0.25`` means +25%.
    """
    if not len(products) == len(previous) == len(current):
        raise ValueError("products, previous and current must have the same length")
    return {
        product: round(now / before - 1, 4)
        for product, before, now in zip(products, previous, current, strict=True)
        if before > 0 and now > before
    }
