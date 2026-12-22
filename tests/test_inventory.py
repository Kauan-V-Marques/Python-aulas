import pytest

from exercises.inventory import (
    factories_below_minimum,
    items_below_minimum,
    needs_restock,
    stock_lookup,
)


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


def test_stock_lookup_rejects_mismatched_lists():
    with pytest.raises(ValueError):
        stock_lookup("mouse", ["tv", "mouse"], [100])


def test_custom_minimums_are_case_insensitive():
    # Before the fix, {"Bebidas": 10} was never matched because only the category was normalized
    assert needs_restock("bebidas", 5, {"Bebidas ": 10})
    assert not needs_restock("BEBIDAS", 10, {"bebidas": 10})


def test_needs_restock_rejects_negative_quantity():
    with pytest.raises(ValueError, match="negative"):
        needs_restock("alimentos", -1)


def test_items_below_minimum_keeps_order_and_quantities():
    products = ["coca", "dolly", "red bull", "matte"]
    assert items_below_minimum(products, [1200, 20, 23, 50], 50) == [
        ("dolly", 20),
        ("red bull", 23),
    ]


def test_items_below_minimum_rejects_mismatched_lists():
    with pytest.raises(ValueError):
        items_below_minimum(["coca"], [1, 2], 50)


def test_factories_below_minimum_edge_cases():
    assert factories_below_minimum([], [], 50) == []
    assert factories_below_minimum(["A"], [[]], 50) == []  # factory without items
    with pytest.raises(ValueError):
        factories_below_minimum(["A", "B"], [[1]], 50)
