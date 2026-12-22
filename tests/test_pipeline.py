import sqlite3
import subprocess
import sys
from contextlib import closing

import pytest

from exercises import api, pipeline


def test_run_reports_every_stage(tmp_path):
    lines = pipeline.run(
        db_path=tmp_path / "vendas.sqlite", chart_dir=tmp_path / "charts", usd_rate=5
    )
    report = "\n".join(lines)

    assert "Rows read: 52 | rejected: 6 | duplicates removed: 2 | clean: 44" in report
    assert "rejected (invalid quantity): 2" in report
    assert "Rows loaded into SQLite: 44" in report
    assert "Top seller: Julia Prado" in report
    assert "Total revenue: R$ 113,494.30" in report
    assert "Total revenue: US$ 22,698.86" in report
    assert (tmp_path / "charts" / "receita_mensal.png").stat().st_size > 0
    assert (tmp_path / "charts" / "receita_por_regiao.png").stat().st_size > 0
    with closing(sqlite3.connect(tmp_path / "vendas.sqlite")) as conn:
        assert conn.execute("SELECT COUNT(*) FROM vendas").fetchone()[0] == 44


def test_run_in_memory_without_charts():
    report = "\n".join(pipeline.run())
    assert "Charts saved" not in report
    assert "US$" not in report


def test_main_prints_the_report(capsys):
    assert pipeline.main(["--usd-rate", "5.5"]) == 0
    assert "US$ 20,635.33" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args",
    [["missing.csv"], ["--usd-rate", "0"], ["--usd-rate", "5", "--fetch-rate"]],
    ids=["missing file", "zero rate", "both rate options"],
)
def test_main_rejects_invalid_arguments(args):
    with pytest.raises(SystemExit) as error:
        pipeline.main(args)
    assert error.value.code == 2


def test_fetch_rate_uses_the_api(monkeypatch, capsys):
    rate = api.ExchangeRate("USD", "BRL", 5.0, None)
    monkeypatch.setattr(api, "get_exchange_rate", lambda pair: rate)
    assert pipeline.main(["--fetch-rate"]) == 0
    assert "US$ 22,698.86 (rate 5.0000" in capsys.readouterr().out


def test_fetch_rate_failure_exits_cleanly(monkeypatch, capsys):
    def offline(pair):
        raise api.ApiError("offline")

    monkeypatch.setattr(api, "get_exchange_rate", offline)
    with pytest.raises(SystemExit) as error:
        pipeline.main(["--fetch-rate"])
    assert error.value.code == 1
    assert "could not fetch the exchange rate" in capsys.readouterr().err


def test_runs_as_a_module():
    result = subprocess.run(
        [sys.executable, "-m", "exercises.pipeline"], capture_output=True, text=True, check=True
    )
    assert "== Database ==" in result.stdout
