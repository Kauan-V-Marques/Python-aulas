import sqlite3
from contextlib import closing
from datetime import date

import pytest

from exercises import database


@pytest.fixture
def conn():
    connection = database.connect()
    database.create_schema(connection)
    yield connection
    connection.close()


def sale(**overrides):
    record = {
        "data": "2024-01-10",
        "vendedor": "Ana",
        "regiao": "Sul",
        "produto": "Mouse",
        "quantidade": 2,
        "preco_unitario": 50.0,
    }
    return record | overrides


def count(conn, table="vendas"):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_schema_can_be_created_twice(conn):
    database.create_schema(conn)
    assert count(conn) == 0


def test_load_creates_dimension_rows_once(conn):
    loaded = database.load_sales(conn, [sale(), sale(produto="Teclado"), sale(vendedor="Bia")])
    assert loaded == 3
    assert count(conn, "vendedores") == 2
    assert count(conn, "produtos") == 2


def test_load_accepts_date_and_datetime_objects(conn):
    import pandas as pd

    database.load_sales(conn, [sale(data=date(2024, 2, 1)), sale(data=pd.Timestamp("2024-03-01"))])
    dates = [row[0] for row in conn.execute("SELECT data FROM vendas ORDER BY data")]
    assert dates == ["2024-02-01", "2024-03-01"]


@pytest.mark.parametrize(
    "bad",
    [sale(quantidade=0), sale(preco_unitario=-1), sale(data="05/01/2024")],
    ids=["zero quantity", "negative price", "non ISO date"],
)
def test_constraints_reject_bad_rows_and_roll_back_the_batch(conn, bad):
    with pytest.raises(sqlite3.IntegrityError):
        database.load_sales(conn, [sale(), bad])
    # The valid row of the same batch was rolled back too, dimensions included
    assert count(conn) == 0
    assert count(conn, "vendedores") == 0


def test_missing_field_is_reported_and_nothing_is_loaded(conn):
    record = sale()
    del record["regiao"]
    with pytest.raises(ValueError, match="record 2 is missing: regiao"):
        database.load_sales(conn, [sale(), record])
    assert count(conn) == 0


def test_foreign_keys_are_enforced(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO vendas (data, vendedor_id, produto_id, regiao, quantidade, preco_unitario)"
            " VALUES ('2024-01-01', 99, 99, 'Sul', 1, 1)"
        )


@pytest.fixture
def loaded(conn, cleaned):
    database.load_sales(conn, cleaned.clean.to_dict("records"))
    return conn


def test_load_the_cleaned_dataset(loaded, cleaned):
    assert count(loaded) == len(cleaned.clean)
    total = loaded.execute(
        "SELECT ROUND(SUM(quantidade * preco_unitario), 2) FROM vendas"
    ).fetchone()[0]
    assert total == pytest.approx(cleaned.clean["receita"].sum())


def test_revenue_by_seller_is_ranked(loaded):
    rows = database.revenue_by_seller(loaded)
    assert [row["posicao"] for row in rows] == [1, 2, 3, 4, 5]
    assert rows[0]["vendedor"] == "Julia Prado"
    assert rows[0]["receita"] == 42546.8
    assert sum(row["vendas"] for row in rows) == 44


def test_monthly_revenue_running_total_and_growth(loaded):
    rows = database.monthly_revenue(loaded)
    assert [row["mes"] for row in rows] == [
        "2024-01",
        "2024-02",
        "2024-03",
        "2024-04",
        "2024-05",
        "2024-06",
    ]
    assert rows[0]["crescimento"] is None
    assert rows[-1]["acumulado"] == pytest.approx(113494.3)
    assert rows[1]["crescimento"] == pytest.approx(
        rows[1]["receita"] / rows[0]["receita"] - 1, abs=1e-4
    )


def test_monthly_revenue_matches_pandas(loaded, cleaned):
    from exercises.cleaning import monthly_summary

    sql = {row["mes"]: row["receita"] for row in database.monthly_revenue(loaded)}
    summary = monthly_summary(cleaned.clean)
    in_pandas = dict(zip(summary["mes"], summary["receita"], strict=True))
    assert sql == pytest.approx(in_pandas)


def test_best_product_by_region(loaded):
    rows = {row["regiao"]: row["produto"] for row in database.best_product_by_region(loaded)}
    assert rows == {
        "Centro-Oeste": "Monitor",
        "Nao informado": "Notebook",
        "Nordeste": "Monitor",
        "Sudeste": "Notebook",
        "Sul": "Notebook",
    }


def test_sales_of_seller_uses_bound_parameters(loaded):
    assert len(database.sales_of_seller(loaded, "Julia Prado")) == 10
    assert database.sales_of_seller(loaded, "Julia Prado' OR '1'='1") == []
    database.sales_of_seller(loaded, "x'; DROP TABLE vendas; --")
    assert count(loaded) == 44


def test_connect_to_a_file(tmp_path):
    path = tmp_path / "vendas.sqlite"
    with closing(database.connect(path)) as conn:
        database.create_schema(conn)
        database.load_sales(conn, [sale()])
    with closing(database.connect(path)) as reopened:
        assert count(reopened) == 1
