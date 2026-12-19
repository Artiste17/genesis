import runpy
import subprocess
import sys
from pathlib import Path

import pytest


CHECKER = (
    Path(__file__).resolve().parents[1]
    / "reproductions"
    / "2026-09-20-clean-room-ai-sessions"
    / "run2"
    / "check_selftest_chain_selection.py"
)


def table_row(rule, probe, jan09b, jan09):
    return f"{rule:38} {probe:52} {jan09b:34} {jan09}"


def chain_row(jan09b, jan09):
    return table_row(
        "chain selection (OBL-C-0008)",
        "height 122/work 262 against tip height 125/work 250",
        jan09b,
        f"{jan09}   [comparison note]",
    )


HEADER = table_row("rule", "probe", "JAN09-B", "JAN09 (v0.1)")
CORRECT_ROW = chain_row("reorganise to the heavier branch", "keep the longer branch")


def test_chain_selection_check_runs_the_portable_wrapper_from_another_directory(tmp_path):
    result = subprocess.run(
        [sys.executable, str(CHECKER)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "PASS chain selection (OBL-C-0008)" in result.stdout


@pytest.mark.parametrize(
    ("rows", "message"),
    [
        ([chain_row("keep the longer branch", "reorganise to the heavier branch")], "outcomes differ"),
        ([], "found 0"),
        ([CORRECT_ROW, CORRECT_ROW], "found 2"),
    ],
    ids=["swapped-mode-columns", "missing-row", "duplicate-row"],
)
def test_chain_selection_check_fails_for_invalid_table_rows(monkeypatch, capsys, rows, message):
    checker = runpy.run_path(str(CHECKER))
    output = "\n".join([HEADER, "-" * 160, *rows])
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: subprocess.CompletedProcess(args, 0, output))

    assert checker["main"]() == 1
    assert message in capsys.readouterr().err
