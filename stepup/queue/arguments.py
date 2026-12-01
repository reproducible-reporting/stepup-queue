# SPDX-FileCopyrightText: 2026 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Checks and defaults of arguments, shared by the API function and the console script.

This module imports nothing beyond StepUp Core,
so that a plan calling `sbatch()` does not load the code that submits and watches jobs.
"""

from stepup.core.exceptions import StepUpError

__all__ = ("DEFAULT_EXT", "RESERVED_EXTS", "check_complete", "normalize_ext")


DEFAULT_EXT = ".sh"
"""The default extension of the job script."""

RESERVED_EXTS = (".log", ".out", ".err", ".ret")
"""The extensions of the files that StepUp Queue and SLURM write next to the job script."""


def normalize_ext(ext: str, name: str) -> str:
    """Check the extension of the job script `slurmjob{ext}` and add a leading dot if needed.

    Parameters
    ----------
    ext
        The extension, with or without a leading dot.
        An empty string stands for `.sh`.
    name
        The name of the argument or the option, used in the error message.

    Returns
    -------
    ext
        The extension with a leading dot.

    Raises
    ------
    StepUpError
        When the extension is one of `RESERVED_EXTS`, in any case.
    """
    if ext == "":
        ext = DEFAULT_EXT
    elif not ext.startswith("."):
        ext = f".{ext}"
    if ext.lower() in RESERVED_EXTS:
        reserved = ", ".join(map(repr, RESERVED_EXTS))
        raise StepUpError(f"`{name}` must not be one of {reserved}, got {ext!r}.")
    return ext


def check_complete(complete: str | None, name: str):
    """Check the command that tells whether the outputs of a job are complete.

    An empty command is rejected because it succeeds, so it would always keep the job.

    Parameters
    ----------
    complete
        The shell command, or `None` when there is none.
    name
        The name of the argument or the option, used in the error message.

    Raises
    ------
    StepUpError
        When the command is empty or only whitespace.
    """
    if complete is not None and complete.strip() == "":
        raise StepUpError(f"`{name}` must not be empty, got {complete!r}.")
