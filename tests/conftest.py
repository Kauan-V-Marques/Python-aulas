from pathlib import Path

import pytest

from exercises import cleaning

DATA = Path(__file__).resolve().parent.parent / "data" / "vendas_2024_bruto.csv"


@pytest.fixture(scope="session")
def raw_sales():
    return cleaning.read_raw_sales(DATA)


@pytest.fixture(scope="session")
def cleaned(raw_sales):
    return cleaning.clean_sales(raw_sales)
