import subprocess
import sys

import pytest

from exercises.__main__ import build_report, main


def test_report_uses_the_notebook_data():
    report = "\n".join(build_report())

    assert "Best month: nov | worst month: dez" in report
    assert "3 of 6 (João, Julia, Ana)" in report
    assert "dolly: only 20 units" in report
    assert "Lira Manufacturing, Python Manufaturas" in report


def test_main_accepts_custom_target(capsys):
    assert main(["--target", "20000"]) == 0
    assert "1 of 6 (Julia)" in capsys.readouterr().out


@pytest.mark.parametrize("args", [["--target", "0"], ["--minimum", "-1"], ["--target", "abc"]])
def test_main_rejects_invalid_arguments(args):
    with pytest.raises(SystemExit) as error:
        main(args)
    assert error.value.code == 2


def test_runs_as_a_module():
    result = subprocess.run(
        [sys.executable, "-m", "exercises"], capture_output=True, text=True, check=True
    )
    assert "== Inventory ==" in result.stdout
