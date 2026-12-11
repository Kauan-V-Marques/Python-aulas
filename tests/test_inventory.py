import pytest

from exercises.inventory import factories_below_minimum, needs_restock, stock_lookup


def test_stock_lookup():
    products = ["tv", "celular", "mouse"]
    stock = [100, 150, 120]
    assert stock_lookup("mouse", products, stock) == 120
    assert stock_lookup("geladeira", products, stock) is None


@pytest.mark.parametrize(
    ("category", "quantity", "expected"),
    [
        ("alimentos", 49, True),
        ("alimentos", 50, False),
        (" Limpeza ", 10, True),
        ("bebidas", 1, False),  # no minimum defined for this category
    ],
)
def test_needs_restock(category, quantity, expected):
    assert needs_restock(category, quantity) is expected


def test_needs_restock_with_custom_minimums():
    assert needs_restock("bebidas", 5, {"bebidas": 10})


def test_factories_below_minimum_lists_each_factory_once():
    factories = ["A", "B", "C"]
    stock = [[7, 2, 500], [60, 70], [10, 900]]
    assert factories_below_minimum(factories, stock, 50) == ["A", "C"]
