"""Lesson 3: cleaning a messy spreadsheet export with pandas.

``data/vendas_2024_bruto.csv`` is a synthetic export with the problems a real
one has: Brazilian number and date formats mixed with ISO ones, names typed
in different cases and with extra spaces, duplicated rows, empty cells and a
few values that cannot be trusted at all.

The approach is the one used in real data pipelines:

1. read everything as text, so nothing is silently converted;
2. parse each column with a small, tested function that returns ``None``
   instead of guessing when a value is invalid;
3. keep the rejected rows, with the reason, instead of dropping them quietly.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import pandas as pd

MISSING_REGION = "Nao informado"
CLEAN_COLUMNS = [
    "data",
    "vendedor",
    "regiao",
    "produto",
    "quantidade",
    "preco_unitario",
    "receita",
]


def strip_accents(text: str) -> str:
    """Remove accents, keeping the base letters.

    >>> strip_accents("Região Unitário João")
    'Regiao Unitario Joao'
    """
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def snake_case(column: str) -> str:
    """Turn a spreadsheet header into a ``snake_case`` column name.

    >>> snake_case(" Valor Unitário (R$) ")
    'valor_unitario_r'
    """
    ascii_text = strip_accents(column).strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", ascii_text).strip("_")


def normalize_name(value: str) -> str | None:
    """Trim, collapse inner spaces and title-case a person or product name.

    Returns ``None`` for an empty value.

    >>> normalize_name("  joão   SILVA ")
    'João Silva'
    >>> normalize_name("   ") is None
    True
    """
    cleaned = " ".join(str(value).split())
    return cleaned.title() if cleaned else None


def parse_brl(value: str) -> float | None:
    """Parse a money amount written in Brazilian or international format.

    The last separator followed by exactly two digits is the decimal one, so
    ``1.234,56``, ``1,234.56``, ``1234,56`` and ``R$ 89.90`` all work, while
    ``1.199`` (no decimals) is read as one thousand one hundred ninety-nine.
    Returns ``None`` when the text is not a number.

    >>> parse_brl("R$ 1.234,56")
    1234.56
    >>> parse_brl("89.90"), parse_brl("1.199"), parse_brl("1,234.56")
    (89.9, 1199.0, 1234.56)
    >>> parse_brl("abc") is None
    True
    """
    text = str(value).replace("R$", "").replace(" ", "").strip()
    if not re.fullmatch(r"[\d.,]*\d", text):
        return None
    match = re.search(r"[.,](\d{2})$", text)
    if match:
        whole = re.sub(r"[.,]", "", text[: match.start()])
        return float(f"{whole or '0'}.{match.group(1)}")
    return float(re.sub(r"[.,]", "", text))


def parse_date(value: str) -> date | None:
    """Parse ``dd/mm/yyyy`` or ISO ``yyyy-mm-dd``; ``None`` if invalid.

    >>> parse_date("05/03/2024"), parse_date("2024-03-05")
    (datetime.date(2024, 3, 5), datetime.date(2024, 3, 5))
    >>> parse_date("31/02/2024") is None
    True
    """
    text = str(value).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def parse_quantity(value: str) -> int | None:
    """Parse a positive whole quantity; ``None`` for anything else.

    >>> parse_quantity(" 3"), parse_quantity("0"), parse_quantity("dois")
    (3, None, None)
    """
    text = str(value).strip()
    if not text.isdigit() or int(text) == 0:
        return None
    return int(text)


def read_raw_sales(path: str | Path) -> pd.DataFrame:
    """Read the raw CSV (``;`` separated) keeping every cell as text."""
    raw = pd.read_csv(path, sep=";", dtype=str, keep_default_na=False, encoding="utf-8")
    return raw.rename(columns=snake_case)


@dataclass
class CleaningResult:
    """Output of :func:`clean_sales`: clean rows, rejected rows and counts."""

    clean: pd.DataFrame
    rejected: pd.DataFrame
    report: dict[str, int] = field(default_factory=dict)


def _rejection_reason(row: pd.Series) -> str | None:
    checks = [
        (row["data"] is None, "invalid date"),
        (row["vendedor"] is None, "missing seller"),
        (row["produto"] is None, "missing product"),
        (row["quantidade"] is None, "invalid quantity"),
        (row["preco_unitario"] is None, "invalid price"),
    ]
    return next((reason for failed, reason in checks if failed), None)


def clean_sales(raw: pd.DataFrame) -> CleaningResult:
    """Clean the raw export and split it into valid and rejected rows.

    Expects the columns produced by :func:`read_raw_sales`: ``data_venda``,
    ``vendedor``, ``regiao``, ``produto``, ``qtd`` and ``valor_unitario``.
    Exact duplicates are detected **after** normalization, so ``"joão silva"``
    and ``"JOÃO SILVA "`` on the same sale count as the same row.
    """
    required = {"data_venda", "vendedor", "regiao", "produto", "qtd", "valor_unitario"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")

    parsed = pd.DataFrame(
        {
            "data": [parse_date(v) for v in raw["data_venda"]],
            "vendedor": [normalize_name(v) for v in raw["vendedor"]],
            "regiao": [normalize_name(v) or MISSING_REGION for v in raw["regiao"]],
            "produto": [normalize_name(v) for v in raw["produto"]],
            "quantidade": [parse_quantity(v) for v in raw["qtd"]],
            "preco_unitario": [parse_brl(v) for v in raw["valor_unitario"]],
        },
        index=raw.index,
        dtype=object,
    )
    reasons = parsed.apply(_rejection_reason, axis=1)
    invalid = reasons.notna()

    rejected = raw[invalid].assign(motivo=reasons[invalid])
    valid = parsed[~invalid]
    deduplicated = valid.drop_duplicates()

    clean = deduplicated.assign(
        data=pd.to_datetime(deduplicated["data"]),
        quantidade=deduplicated["quantidade"].astype("int64"),
        preco_unitario=deduplicated["preco_unitario"].astype("float64"),
    )
    clean = clean.assign(receita=(clean["quantidade"] * clean["preco_unitario"]).round(2))
    clean = clean.sort_values(["data", "vendedor", "produto"]).reset_index(drop=True)

    report = {
        "rows_read": len(raw),
        "rejected": int(invalid.sum()),
        "duplicates_removed": len(valid) - len(deduplicated),
        "rows_clean": len(clean),
    }
    return CleaningResult(clean=clean[CLEAN_COLUMNS], rejected=rejected, report=report)


def monthly_summary(clean: pd.DataFrame) -> pd.DataFrame:
    """Revenue, number of sales, average ticket and month-over-month growth.

    The growth of the first month is ``NaN`` (there is nothing to compare with).
    """
    months = clean["data"].dt.to_period("M").astype(str).rename("mes")
    summary = clean.groupby(months).agg(
        receita=("receita", "sum"), vendas=("receita", "size"), unidades=("quantidade", "sum")
    )
    summary["ticket_medio"] = (summary["receita"] / summary["vendas"]).round(2)
    summary["crescimento"] = summary["receita"].pct_change().round(4)
    summary["receita"] = summary["receita"].round(2)
    return summary.reset_index()


def revenue_pivot(clean: pd.DataFrame) -> pd.DataFrame:
    """Revenue by region (rows) and product (columns), with totals."""
    return pd.pivot_table(
        clean,
        values="receita",
        index="regiao",
        columns="produto",
        aggfunc="sum",
        fill_value=0,
        margins=True,
        margins_name="Total",
    ).round(2)
