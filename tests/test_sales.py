import pytest

from exercises.sales import (
    best_and_worst_month,
    count_above_target,
    flat_bonus,
    revenue_by_product,
    sellers_who_hit_target,
    tiered_bonus,
    year_over_year_growth,
)


@pytest.mark.parametrize(
    ("sales", "target", "expected"),
    [
        (10_000, 20_000, 0.0),  # below target
        (30_000, 20_000, 900.0),  # 3%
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


@pytest.mark.parametrize(("sales", "target"), [(-1, 20_000), (1000, 0), (1000, -5)])
def test_tiered_bonus_rejects_invalid_values(sales, target):
    with pytest.raises(ValueError):
        tiered_bonus(sales, target)


@pytest.mark.parametrize("rate", [-0.1, 1.5])
def test_flat_bonus_rejects_invalid_rate(rate):
    with pytest.raises(ValueError, match="rate"):
        flat_bonus([1000], target=500, rate=rate)


def test_flat_bonus_with_custom_rate_and_empty_list():
    assert flat_bonus([2000, 100], target=1000, rate=0.05) == [100.0, 0.0]
    assert flat_bonus([], target=1000) == []


def test_count_above_target_counts_exact_target():
    assert count_above_target([], 1000) == 0
    assert count_above_target([1000, 1000], 1000) == 2


def test_sellers_who_hit_target():
    sales = [("João", 15000), ("Julia", 27000), ("Marcus", 9900), ("Ana", 10000)]
    assert sellers_who_hit_target(sales, 10000) == [
        ("João", 15000),
        ("Julia", 27000),
        ("Ana", 10000),
    ]


def test_best_and_worst_month_ties_and_empty():
    assert best_and_worst_month(["jan", "fev", "mar"], [5, 5, 1]) == ("jan", "mar")
    with pytest.raises(ValueError):
        best_and_worst_month([], [])


def test_year_over_year_growth_skips_products_without_previous_sales():
    assert year_over_year_growth(["novo", "tv"], [0, 100], [500, 150]) == {"tv": 0.5}


def test_year_over_year_growth_rejects_mismatched_lists():
    with pytest.raises(ValueError):
        year_over_year_growth(["a", "b"], [1], [2, 3])


def test_revenue_by_product():
    revenue = revenue_by_product(["livro", "kindle"], [(50_000, 40), (1_900, 400)])
    assert revenue == {"livro": 2_000_000, "kindle": 760_000}


def test_revenue_by_product_validates_input():
    with pytest.raises(ValueError, match="same length"):
        revenue_by_product(["livro"], [])
    with pytest.raises(ValueError, match="price"):
        revenue_by_product(["livro"], [(10, -1)])
