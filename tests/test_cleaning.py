import math
from datetime import date

import pandas as pd
import pytest

from exercises.cleaning import (
    MISSING_REGION,
    clean_sales,
    monthly_summary,
    normalize_name,
    parse_brl,
    parse_date,
    parse_quantity,
    revenue_pivot,
    snake_case,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("R$ 1.234,56", 1234.56),
        ("1.234,56", 1234.56),
        ("1,234.56", 1234.56),
        ("1234,56", 1234.56),
        ("R$ 89.90", 89.9),
        ("1.199", 1199.0),
        ("1.234.567,89", 1234567.89),
        (",50", 0.5),
        ("  349,00 ", 349.0),
    ],
)
def test_parse_brl_accepts_brazilian_and_international_formats(text, expected):
    assert parse_brl(text) == expected


@pytest.mark.parametrize("text", ["abc", "", "R$", "-10,00", "12,3a", "1..2,00x"])
def test_parse_brl_rejects_what_is_not_a_price(text):
    assert parse_brl(text) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("05/03/2024", date(2024, 3, 5)),
        ("2024-03-05", date(2024, 3, 5)),
        (" 29/02/2024 ", date(2024, 2, 29)),
    ],
)
def test_parse_date(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text", ["31/02/2024", "2024/03/05", "", "ontem", "29/02/2023"])
def test_parse_date_rejects_invalid_dates(text):
    assert parse_date(text) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [("3", 3), (" 12 ", 12), ("0", None), ("-1", None), ("2.5", None), ("", None)],
)
def test_parse_quantity(text, expected):
    assert parse_quantity(text) == expected


def test_snake_case_and_normalize_name():
    assert snake_case("Data Venda") == "data_venda"
    assert snake_case("Região") == "regiao"
    assert normalize_name("JOÃO  silva ") == "João Silva"
    assert normalize_name("") is None


def test_read_raw_sales_keeps_text_and_renames_columns(raw_sales):
    assert list(raw_sales.columns) == [
        "data_venda",
        "vendedor",
        "regiao",
        "produto",
        "qtd",
        "valor_unitario",
    ]
    assert len(raw_sales) == 52
    # Nothing was converted on reading: prices are still the original text
    assert raw_sales["valor_unitario"].map(type).eq(str).all()


def test_clean_sales_report_adds_up(cleaned):
    report = cleaned.report
    assert report == {"rows_read": 52, "rejected": 6, "duplicates_removed": 2, "rows_clean": 44}
    assert (
        report["rows_read"]
        == report["rejected"] + report["duplicates_removed"] + report["rows_clean"]
    )


def test_every_rejected_row_has_a_reason(cleaned):
    assert sorted(cleaned.rejected["motivo"]) == [
        "invalid date",
        "invalid price",
        "invalid quantity",
        "invalid quantity",
        "missing product",
        "missing seller",
    ]
    # Rejected rows keep the original text for whoever fixes the source
    assert "abc" in set(cleaned.rejected["valor_unitario"])


def test_clean_rows_have_proper_types_and_names(cleaned):
    clean = cleaned.clean
    assert pd.api.types.is_datetime64_any_dtype(clean["data"])
    assert pd.api.types.is_integer_dtype(clean["quantidade"])
    assert pd.api.types.is_float_dtype(clean["preco_unitario"])
    assert set(clean["vendedor"]) == {
        "Ana Souza",
        "João Silva",
        "Julia Prado",
        "Marcus Lima",
        "Maria Costa",
    }
    assert set(clean["produto"]) == {"Headset", "Monitor", "Mouse", "Notebook", "Teclado"}
    assert (clean["quantidade"] > 0).all()
    assert clean["data"].is_monotonic_increasing


def test_revenue_is_quantity_times_price(cleaned):
    clean = cleaned.clean
    assert (clean["receita"] - clean["quantidade"] * clean["preco_unitario"]).abs().max() < 0.005
    assert round(clean["receita"].sum(), 2) == 113494.3


def test_missing_region_is_labeled_not_dropped(cleaned):
    assert (cleaned.clean["regiao"] == MISSING_REGION).sum() == 5


def test_duplicates_are_found_after_normalization():
    raw = pd.DataFrame(
        {
            "data_venda": ["05/01/2024", "2024-01-05"],
            "vendedor": ["joão silva", " JOÃO  SILVA"],
            "regiao": ["Sul", "sul"],
            "produto": ["mouse", "Mouse "],
            "qtd": ["2", "2"],
            "valor_unitario": ["89,90", "R$ 89.90"],
        }
    )
    result = clean_sales(raw)
    assert result.report["duplicates_removed"] == 1
    assert len(result.clean) == 1


def test_clean_sales_requires_the_expected_columns():
    with pytest.raises(ValueError, match="missing columns: qtd"):
        clean_sales(
            pd.DataFrame(columns=["data_venda", "vendedor", "regiao", "produto", "valor_unitario"])
        )


def test_monthly_summary(cleaned):
    summary = monthly_summary(cleaned.clean)
    assert list(summary["mes"]) == [
        "2024-01",
        "2024-02",
        "2024-03",
        "2024-04",
        "2024-05",
        "2024-06",
    ]
    assert summary["vendas"].sum() == 44
    assert math.isnan(summary.loc[0, "crescimento"])
    jan, feb = summary.loc[0], summary.loc[1]
    assert feb["crescimento"] == pytest.approx(feb["receita"] / jan["receita"] - 1, abs=1e-4)
    assert jan["ticket_medio"] == round(jan["receita"] / jan["vendas"], 2)


def test_revenue_pivot_totals_match(cleaned):
    pivot = revenue_pivot(cleaned.clean)
    assert pivot.loc["Total", "Total"] == pytest.approx(113494.3)
    assert pivot.drop(index="Total", columns="Total").to_numpy().sum() == pytest.approx(113494.3)
    assert "Nao informado" in pivot.index
