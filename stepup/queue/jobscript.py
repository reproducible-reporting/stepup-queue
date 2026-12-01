# SPDX-FileCopyrightText: 2026 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""The name of the job script in the working directory of a job."""

from stepup.core.exceptions import StepUpError

__all__ = ("RESERVED_EXTS", "normalize_ext")


RESERVED_EXTS = (".log", ".out", ".err", ".ret")
"""The extensions of the files that StepUp Queue and SLURM write next to the job script."""


def normalize_ext(ext: str) -> str:
    """Check the extension of the job script `slurmjob{ext}` and add a leading dot if needed.

    Parameters
    ----------
    ext
        The extension, with or without a leading dot.
        An empty string stands for `.sh`.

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
        ext = ".sh"
    elif not ext.startswith("."):
        ext = f".{ext}"
    if ext.lower() in RESERVED_EXTS:
        raise StepUpError(
            f"Invalid extension {ext!r}. Must not be one of: {', '.join(RESERVED_EXTS)}."
        )
    return ext
