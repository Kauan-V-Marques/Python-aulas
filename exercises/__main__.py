"""Run the revisited exercises on the notebook data: ``python -m exercises``.

Prints a short business report (sales, inventory and text) so the functions
can be seen working without opening the notebooks or typing ``input()`` values.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from exercises.inventory import factories_below_minimum, items_below_minimum
from exercises.sales import (
    best_and_worst_month,
    count_above_target,
    revenue_by_product,
    sellers_who_hit_target,
    year_over_year_growth,
)
from exercises.text import email_provider, financial_summary

# Data copied from the part 2 notebook exercises.
MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MONTHLY_SALES = [25000, 29000, 22200, 17750, 15870, 19900, 19850, 20120, 17540, 15555, 49051, 9650]
SELLERS = [
    ("João", 15000),
    ("Julia", 27000),
    ("Marcus", 9900),
    ("Maria", 3750),
    ("Ana", 10300),
    ("Alon", 7870),
]
PRODUCTS = ["iphone", "galaxy", "ipad", "tv", "máquina de café", "kindle"]
SALES_2019 = [558147, 712350, 573823, 405252, 718654, 531580]
SALES_2020 = [951642, 244295, 26964, 787604, 867660, 78830]
ECOMMERCE = {"computador": (10000, 2500), "livro": (50000, 40), "tablet": (7000, 1200)}
DRINKS = ["coca", "pepsi", "dolly", "red bull", "matte"]
DRINK_STOCK = [1200, 300, 20, 23, 50]
FACTORIES = ["Lira Manufacturing", "Fábrica Hashtag", "Python Manufaturas"]
FACTORY_STOCK = [[294, 125, 47, 7], [648, 816, 310, 555], [832, 683, 10, 449]]


def build_report(target: float = 10_000, minimum: int = 50) -> list[str]:
    """Return the report lines for the given sales target and minimum stock."""
    best, worst = best_and_worst_month(MONTHS, MONTHLY_SALES)
    hit = sellers_who_hit_target(SELLERS, target)
    growth = year_over_year_growth(PRODUCTS, SALES_2019, SALES_2020)
    revenue = revenue_by_product(list(ECOMMERCE), list(ECOMMERCE.values()))
    low_items = items_below_minimum(DRINKS, DRINK_STOCK, minimum)

    lines = ["== Sales =="]
    lines.append(f"Best month: {best} | worst month: {worst}")
    reached = count_above_target([value for _, value in SELLERS], target)
    names = ", ".join(name for name, _ in hit) or "none"
    lines.append(f"Sellers who hit the {target:,.0f} target: {reached} of {len(SELLERS)} ({names})")
    lines += [f"  {name}: {rate:+.1%} vs. last year" for name, rate in growth.items()]
    lines += [f"  revenue {name}: {value:,.2f}" for name, value in revenue.items()]
    lines.append(financial_summary(revenue=1300, cost=500))
    lines.append("== Inventory ==")
    lines += [f"  {name}: only {qty} units (minimum {minimum})" for name, qty in low_items]
    below = factories_below_minimum(FACTORIES, FACTORY_STOCK, minimum)
    lines.append(f"Factories with items below the minimum: {', '.join(below) or 'none'}")
    lines.append("== Text ==")
    lines.append(f"Provider of lira@yahoo.com.br: {email_provider('lira@yahoo.com.br')}")
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m exercises", description=__doc__.split("\n")[0])
    parser.add_argument("--target", type=float, default=10_000, help="sales target (default 10000)")
    parser.add_argument("--minimum", type=int, default=50, help="minimum stock level (default 50)")
    args = parser.parse_args(argv)
    if args.target <= 0 or args.minimum < 0:
        parser.error("--target must be positive and --minimum cannot be negative")
    print("\n".join(build_report(args.target, args.minimum)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
