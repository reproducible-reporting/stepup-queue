# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Utility functions for the StepUp queue module."""

import subprocess
from itertools import chain
from typing import Any

from rich.console import Console

from stepup.core.exceptions import ProgramNotFoundError
from stepup.core.path import Path

__all__ = (
    "DONE_STATES",
    "KNOWN_JOB_STATES",
    "parse_sbatch",
    "run_program",
    "search_jobs",
)


# From: https://slurm.schedmd.com/job_state_codes.html
KNOWN_JOB_STATES = {
    # -- Job states
    # done
    "BOOT_FAIL",
    "CANCELLED",
    "COMPLETED",
    "DEADLINE",
    "FAILED",
    "NODE_FAIL",
    "OUT_OF_MEMORY",
    "PREEMPTED",
    "TIMEOUT",
    # waiting or running
    "PENDING",
    "RUNNING",
    "SUSPENDED",
    # -- Job flags
    # done
    "LAUNCH_FAILED",
    "RECONFIG_FAIL",
    "REVOKED",
    "STOPPED",
    # waiting or running
    "COMPLETING",
    "CONFIGURING",
    "EXPEDITING",
    "POWER_UP_NODE",
    "REQUEUED",
    "REQUEUE_FED",
    "REQUEUE_HOLD",
    "RESIZING",
    "RESV_DEL_HOLD",
    "SIGNALING",
    "SPECIAL_EXIT",
    "STAGE_OUT",
    "UPDATE_DB",
    # -- Specific to this script
    # to be ignored (same as waiting or running), must not be logged
    "invalid",
    "unlisted",
}

DONE_STATES = {
    "BOOT_FAIL",
    "CANCELLED",
    "COMPLETED",
    "DEADLINE",
    "FAILED",
    "NODE_FAIL",
    "OUT_OF_MEMORY",
    "PREEMPTED",
    "TIMEOUT",
    "LAUNCH_FAILED",
    "RECONFIG_FAIL",
    "REVOKED",
    "STOPPED",
}


def search_jobs(paths: list[Path], console: Console | None = None) -> list[Path]:
    """Recursively search for slurmjob.log files in the specified directories.

    Parameters
    ----------
    paths
        List of directories to search in.
    console
        Rich console for printing warnings.
        When `None`, no warnings are printed.

    Returns
    -------
    paths_log
        Sorted list of found slurmjob.log file paths, normalized.
        A log file found in a search path itself has no directory part.
    """
    paths_log = set()
    for path in paths:
        if not path.exists():
            if console is not None:
                console.print(f"[red]# WARNING: Path {path} does not exist.[/]")
            continue
        if not path.is_dir():
            if console is not None:
                console.print(f"[red]# WARNING: Path {path} is not a directory.[/]")
            continue
        for path_sub in chain([path], path.walkdirs()):
            path_log = path_sub / "slurmjob.log"
            if path_log.is_file():
                paths_log.add(path_log.normpath())
    return sorted(paths_log)


def parse_sbatch(stdout: str) -> tuple[int, str | None]:
    """Parse the 'parsable' output of sbatch."""
    words = stdout.split(";")
    if len(words) == 1:
        return int(words[0]), None
    if len(words) == 2:
        return int(words[0]), words[1]
    raise ValueError(f"Cannot parse sbatch output: {stdout}")


def run_program(args: list[str], *, check: bool, **kwargs: Any) -> subprocess.CompletedProcess:
    """Run a program with `subprocess.run()`, and report a program that is not found.

    Parameters
    ----------
    args
        The program, followed by its arguments.
    check
        When `True`, a non-zero exit code raises a `subprocess.CalledProcessError`.
    kwargs
        Further keyword arguments of `subprocess.run()`.

    Returns
    -------
    completed
        The result of `subprocess.run()`.

    Raises
    ------
    ProgramNotFoundError
        When the program is not found.
        Other errors of `subprocess.run()` are raised unchanged,
        e.g. the `FileNotFoundError` for a working directory that does not exist.
    """
    try:
        return subprocess.run(args, check=check, **kwargs)
    except FileNotFoundError as exc:
        if exc.filename != args[0]:
            raise
        raise ProgramNotFoundError(args[0], exc.errno, exc.strerror, exc.filename) from exc
