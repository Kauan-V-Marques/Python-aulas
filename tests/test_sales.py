import pytest

from exercises.sales import (
    best_and_worst_month,
    count_above_target,
    flat_bonus,
    tiered_bonus,
    year_over_year_growth,
)


@pytest.mark.parametrize(
    ("sales", "target", "expected"),
    [
        (10_000, 20_000, 0.0),     # below target
        (30_000, 20_000, 900.0),   # 3%
        (50_000, 20_000, 3500.0),  # more than double: 7%
        (40_000, 20_000, 1200.0),  # exactly double is still 3%
    ],
)
def test_tiered_bonus(sales, target, expected):
    assert tiered_bonus(sales, target) == expected


def test_flat_bonus_only_for_who_reached_target():
    assert flat_bonus([1000, 770, 2700], target=1000) == [100.0, 0.0, 270.0]


def test_count_above_target():
    sales = [1200, 300, 800, 1500, 1900, 999, 1000]
    assert count_above_target(sales, 1000) == 4


def test_best_and_worst_month():
    months = ["jan", "fev", "mar"]
    assert best_and_worst_month(months, [25_000, 49_051, 9_650]) == ("fev", "mar")


def test_best_and_worst_month_rejects_mismatched_lists():
    with pytest.raises(ValueError):
        best_and_worst_month(["jan"], [1, 2])


def test_year_over_year_growth_keeps_only_products_that_grew():
    growth = year_over_year_growth(
        ["iphone", "galaxy", "tv"],
        [558_147, 712_350, 405_252],
        [951_642, 244_295, 787_604],
    )
    assert set(growth) == {"iphone", "tv"}
    assert growth["iphone"] == pytest.approx(0.705, abs=1e-3)
