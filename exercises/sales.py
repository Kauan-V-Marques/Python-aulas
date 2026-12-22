"""Sales exercises from the notebooks, refactored into pure functions.

Each function mirrors an exercise from ``parte-1`` or ``parte-2`` but returns
values instead of printing, so the logic can be reused and unit tested.
"""

from __future__ import annotations

from collections.abc import Sequence


def _check_non_negative(**values: float) -> None:
    for name, value in values.items():
        if value < 0:
            raise ValueError(f"{name} cannot be negative (got {value})")


def tiered_bonus(sales: float, target: float) -> float:
    """Return the bonus for a salesperson (part 1, ``if/elif/else``).

    - below the target: no bonus
    - more than twice the target: 7% of sales
    - otherwise: 3% of sales

    >>> tiered_bonus(30_000, 20_000)
    900.0
    >>> tiered_bonus(50_000, 20_000)
    3500.0
    """
    _check_non_negative(sales=sales)
    if target <= 0:
        raise ValueError(f"target must be positive (got {target})")
    if sales < target:
        return 0.0
    if sales > 2 * target:
        return round(0.07 * sales, 2)
    return round(0.03 * sales, 2)


def flat_bonus(sales: Sequence[float], target: float, rate: float = 0.10) -> list[float]:
    """Return the bonus of each employee who reached the target (part 1).

    Replaces the three copy-pasted ``if`` blocks of the notebook with a loop.
    Employees below the target get ``0.0``.

    >>> flat_bonus([1000, 770, 2700], target=1000)
    [100.0, 0.0, 270.0]
    """
    if not 0 <= rate <= 1:
        raise ValueError(f"rate must be between 0 and 1 (got {rate})")
    return [round(value * rate, 2) if value >= target else 0.0 for value in sales]


def count_above_target(sales: Sequence[float], target: float) -> int:
    """Count how many values reached the target (part 2, ``for`` loop).

    >>> count_above_target([1200, 300, 1000], 1000)
    2
    """
    return sum(1 for value in sales if value >= target)


def sellers_who_hit_target(
    sales: Sequence[tuple[str, float]], target: float
) -> list[tuple[str, float]]:
    """Return ``(seller, sales)`` pairs that reached the target (part 2, nested lists).

    >>> sellers_who_hit_target([("João", 15000), ("Marcus", 9900)], 10000)
    [('João', 15000)]
    """
    return [(seller, value) for seller, value in sales if value >= target]


def best_and_worst_month(months: Sequence[str], sales: Sequence[float]) -> tuple[str, str]:
    """Return the best and the worst month by sales (part 2, ``max``/``min``).

    Ties go to the first month with that value, like ``list.index``.

    >>> best_and_worst_month(["jan", "fev", "mar"], [25_000, 49_051, 9_650])
    ('fev', 'mar')
    """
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

    Growth is ``current / previous - 1``, e.g. ``0.25`` means +25%. Products
    without sales in the previous year are skipped, because their growth rate
    is undefined (division by zero).

    >>> year_over_year_growth(["tv", "radio"], [100, 50], [125, 40])
    {'tv': 0.25}
    """
    if not len(products) == len(previous) == len(current):
        raise ValueError("products, previous and current must have the same length")
    return {
        product: round(now / before - 1, 4)
        for product, before, now in zip(products, previous, current, strict=True)
        if before > 0 and now > before
    }


def revenue_by_product(
    products: Sequence[str], quantity_and_price: Sequence[tuple[float, float]]
) -> dict[str, float]:
    """Return the revenue (quantity x price) of each product (part 2, e-commerce exercise).

    >>> revenue_by_product(["livro", "kindle"], [(50_000, 40), (1_900, 400)])
    {'livro': 2000000, 'kindle': 760000}
    """
    if len(products) != len(quantity_and_price):
        raise ValueError("products and quantity_and_price must have the same length")
    revenue = {}
    for product, (quantity, price) in zip(products, quantity_and_price, strict=True):
        _check_non_negative(quantity=quantity, price=price)
        revenue[product] = quantity * price
    return revenue
