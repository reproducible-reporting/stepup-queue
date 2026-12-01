# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Application programming interface for StepUp Queue."""

import shlex
from collections.abc import Iterable

from stepup.core.api import run
from stepup.core.exceptions import StepUpError
from stepup.core.path import StrPath, coerce_paths
from stepup.core.stepinfo import StepInfo

from .env_vars import ONCHANGE_POLICIES
from .jobscript import DEFAULT_EXT, check_complete, normalize_ext

__all__ = ("sbatch",)


def sbatch(
    workdir: StrPath,
    *,
    inp: StrPath | Iterable[StrPath] = (),
    env: str | Iterable[str] = (),
    out: StrPath | Iterable[StrPath] = (),
    vol: StrPath | Iterable[StrPath] = (),
    ext: str = DEFAULT_EXT,
    rc: str | None = None,
    onchange: str | None = None,
    complete: str | None = None,
    optional: bool = False,
    resources: dict[str, int] | str | None = None,
    duration: float | None = None,
) -> StepInfo:
    """Submit a SLURM job script and wait until the job has finished.

    The following filename conventions are used in the given working directory:

    - `slurmjob{ext}` is the job script to be submitted.
    - `slurmjob.log` is StepUp Queue's log file keeping track of the job's status.
    - `slurmjob.out` is the job's output file (written by SLURM).
    - `slurmjob.err` is the job's error file (written by SLURM).
    - `slurmjob.ret` is the job's return code (written by a wrapper script).

    Hence, you can only have one job script per working directory,
    and it is strongly recommended to use meaningful directory names.
    Within the directory, try to use as much as possible exactly the same file names for all jobs.

    When the step runs, it submits the job unless this was done before,
    and then waits until the job has finished.
    When the job has already finished, the step is essentially a no-op.

    Parameters
    ----------
    workdir
        The working directory of the step, which contains the job script and the files above.
        The job is submitted from this directory.
        See `stepup.core.api.step()` for details.
    inp
        Input files of the job, in addition to the job script.
        Relative paths are interpreted relative to `workdir`.
        See `stepup.core.api.step()` for details.
    env
        Environment variables to which the job is sensitive.
        See `stepup.core.api.step()` for details.
    out
        Output files of the job, in addition to `slurmjob.out`, `slurmjob.err` and `slurmjob.ret`.
        Relative paths are interpreted relative to `workdir`.
        See `stepup.core.api.step()` for details.
    vol
        Volatile files of the job, in addition to `slurmjob.log`.
        Relative paths are interpreted relative to `workdir`.
        See `stepup.core.api.step()` for details.
    ext
        The filename extension of the jobscript.
        The full name is `f"slurmjob{ext}"`.
        The default is `.sh`, which an empty string also stands for.
        A missing leading dot is added.
        Extensions `.log`, `.out`, `.err` and `.ret` are not allowed.
    rc
        A resource configuration that runs in the same shell, right before the `sbatch` command.
        For example, it can run `module swap cluster/something` or prepare other resources.
        When multiple instructions are needed, put them in a file, e.g. `rc.sh`,
        and pass `source rc.sh` here.
        That file then usually belongs in the `inp` list too.
    onchange
        Policy when the inputs of a previously submitted job have changed.
        Must be one of `"raise"`, `"resubmit"` or `"ignore"`.
        When `None`, `sq-sbatch-and-wait` uses `${STEPUP_QUEUE_ONCHANGE}`,
        or `"raise"` when the variable is not set.
        Changing `STEPUP_QUEUE_ONCHANGE` does not cause the steps of `sbatch()` to run again.
    complete
        A shell command that tells whether the outputs of the job are complete,
        e.g. `"test -f result.txt"`.
        The command is executed in the working directory
        when the inputs of a previously submitted job have changed.
        A zero exit code keeps the existing job, as if its inputs had not changed.
        A non-zero exit code applies the `onchange` policy.
        Hence, with `onchange="resubmit"`, a job whose inputs have changed is only resubmitted
        when outputs are missing.
        This is useful for job scripts that skip work whose outputs already exist.
        With `onchange="raise"`, an error is only raised when outputs are missing.
        Only used when `onchange` is not `"ignore"`,
        because that policy keeps the existing job anyway.
    optional
        When `True`, the step is only executed when needed by other steps.
    resources
        Named resources required to run this step, e.g. `{"gpu": 1}`.
        See `stepup.core.api.step()` for details.
        These resources are held by the step while it waits for the job,
        and are unrelated to the resources that the job requests from SLURM.
    duration
        An initial estimate of the step's wall time in seconds.
        See `stepup.core.api.step()` for details.

    Returns
    -------
    step_info
        Holds relevant information of the step, useful for defining follow-up steps.

    Raises
    ------
    StepUpError
        When `ext` is `.log`, `.out`, `.err` or `.ret`,
        when `onchange` is not one of the policies above,
        or when `complete` is empty or only whitespace.

    Notes
    -----
    Environment variables in all path arguments are substituted immediately,
    and the variables referenced are added to the calling step's `env_deps` list with `amend()`.
    These substitutions are based on the state of `os.environ` in the calling script,
    at the time this function is called, not when the step is executed.
    """
    ext = normalize_ext(ext, "ext")
    if onchange is not None and onchange not in ONCHANGE_POLICIES:
        policies = ", ".join(map(repr, ONCHANGE_POLICIES))
        raise StepUpError(f"`onchange` must be one of {policies}, got {onchange!r}.")
    check_complete(complete, "complete")
    # The options are written in a fixed order, and only when they differ from the default,
    # because the command is part of the input digest that `slurmjob.log` records.
    parts = ["sq-sbatch-and-wait"]
    if ext != DEFAULT_EXT:
        parts.append(f"--ext={shlex.quote(ext)}")
    if rc is not None:
        parts.append(f"--rc={shlex.quote(rc)}")
    if onchange is not None:
        parts.append(f"--onchange={onchange}")
    if complete is not None and onchange != "ignore":
        parts.append(f"--complete={shlex.quote(complete)}")
    return run(
        " ".join(parts),
        inp=[f"slurmjob{ext}", *coerce_paths(inp)],
        env=env,
        out=["slurmjob.out", "slurmjob.err", "slurmjob.ret", *coerce_paths(out)],
        vol=["slurmjob.log", *coerce_paths(vol)],
        workdir=workdir,
        optional=optional,
        resources=resources,
        duration=duration,
    )
