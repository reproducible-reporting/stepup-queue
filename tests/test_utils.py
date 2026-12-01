# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Unit tests for stepup.queue.utils."""

import errno
import subprocess
import sys

import pytest

from stepup.core.exceptions import ProgramNotFoundError, ReportedError
from stepup.queue.utils import parse_sbatch, run_program


def test_parse_sbatch():
    assert parse_sbatch("123") == (123, None)
    assert parse_sbatch("123;clu") == (123, "clu")


def test_run_program():
    cp = run_program(
        [sys.executable, "-c", "print('hello')"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert cp.returncode == 0
    assert cp.stdout == "hello\n"


def fake_run_not_found(filename: str):
    """Return a stub of `subprocess.run` that raises a `FileNotFoundError` for `filename`."""

    def fake_run(args, **kwargs):
        raise FileNotFoundError(errno.ENOENT, "No such file or directory", filename)

    return fake_run


def test_run_program_not_found(monkeypatch):
    monkeypatch.setattr(subprocess, "run", fake_run_not_found("sacct"))
    with pytest.raises(ProgramNotFoundError) as exc_info:
        run_program(["sacct", "-X"], check=False)
    assert str(exc_info.value) == "Cannot start sacct: No such file or directory."


def test_run_program_other_file_not_found(monkeypatch):
    """A missing working directory is not reported as a missing program."""
    monkeypatch.setattr(subprocess, "run", fake_run_not_found("no-such-dir"))
    with pytest.raises(FileNotFoundError) as exc_info:
        run_program(["sacct", "-X"], check=False, cwd="no-such-dir")
    assert not isinstance(exc_info.value, ReportedError)
