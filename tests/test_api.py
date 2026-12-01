# SPDX-FileCopyrightText: 2026 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Unit tests for the API functions used in plan.py."""

import shlex

import pytest

from stepup.core.exceptions import StepUpError
from stepup.core.pytest import RunCall, parse_command, record_run
from stepup.queue import api as api_mod


@pytest.fixture
def run_calls(monkeypatch) -> list[RunCall]:
    return record_run(monkeypatch, api_mod)


def test_sbatch_defaults(run_calls: list[RunCall]):
    api_mod.sbatch("job")
    assert run_calls[0].command == "sq-sbatch-and-wait"
    assert run_calls[0].kwargs["workdir"] == "job"
    args = parse_command(run_calls[0])
    assert args.ext == ".sh"
    assert args.rc is None
    assert args.onchange is None
    assert args.complete is None


def test_sbatch_options(run_calls: list[RunCall]):
    api_mod.sbatch(
        "job",
        ext=".py",
        rc="module swap cluster/joltik",
        onchange="resubmit",
        complete="test -f out.txt && test -f done.txt",
    )
    assert shlex.split(run_calls[0].command) == [
        "sq-sbatch-and-wait",
        "--ext=.py",
        "--rc=module swap cluster/joltik",
        "--onchange=resubmit",
        "--complete=test -f out.txt && test -f done.txt",
    ]
    args = parse_command(run_calls[0])
    assert args.ext == ".py"
    assert args.rc == "module swap cluster/joltik"
    assert args.onchange == "resubmit"
    assert args.complete == "test -f out.txt && test -f done.txt"


def test_sbatch_complete_ignored(run_calls: list[RunCall]):
    api_mod.sbatch("job", onchange="ignore", complete="test -f out.txt")
    assert run_calls[0].command == "sq-sbatch-and-wait --onchange=ignore"
    args = parse_command(run_calls[0])
    assert args.onchange == "ignore"
    assert args.complete is None


@pytest.mark.parametrize("complete", ["", "  "])
def test_sbatch_empty_complete_ignored(run_calls: list[RunCall], complete: str):
    with pytest.raises(StepUpError, match="`complete` must not be empty"):
        api_mod.sbatch("job", onchange="ignore", complete=complete)
    assert run_calls == []


@pytest.mark.parametrize(("ext", "expected"), [("", ".sh"), (".sh", ".sh"), ("py", ".py")])
def test_sbatch_normalize_ext(run_calls: list[RunCall], ext: str, expected: str):
    api_mod.sbatch("job", ext=ext)
    assert run_calls[0].kwargs["inp"][0] == f"slurmjob{expected}"
    assert ("--ext" in run_calls[0].command) == (expected != ".sh")
    assert run_calls[0].kwargs["inp"][0] == f"slurmjob{parse_command(run_calls[0]).ext}"


@pytest.mark.parametrize("ext", [".log", "out", ".err", ".ret", ".LOG", "Out"])
def test_sbatch_invalid_ext(run_calls: list[RunCall], ext: str):
    with pytest.raises(
        StepUpError, match=r"`ext` must not be one of '\.log', '\.out', '\.err', '\.ret', got "
    ):
        api_mod.sbatch("job", ext=ext)
    assert run_calls == []


def test_sbatch_invalid_onchange(run_calls: list[RunCall]):
    with pytest.raises(
        StepUpError, match=r"`onchange` must be one of 'raise', 'resubmit', .*, got 'whatever'"
    ):
        api_mod.sbatch("job", onchange="whatever")
    assert run_calls == []


@pytest.mark.parametrize("complete", ["", "  "])
def test_sbatch_empty_complete(run_calls: list[RunCall], complete: str):
    with pytest.raises(StepUpError, match="`complete` must not be empty"):
        api_mod.sbatch("job", complete=complete)
    assert run_calls == []
