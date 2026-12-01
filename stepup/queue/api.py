# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""StepUp Queue API functions to build workflows."""

import shlex
from collections.abc import Collection

from stepup.core.api import run
from stepup.core.exceptions import StepUpError
from stepup.core.path import StrPath, coerce_paths
from stepup.core.stepinfo import StepInfo

from .env_vars import ONCHANGE_POLICIES

__all__ = ("sbatch",)


def sbatch(
    workdir: StrPath,
    *,
    ext: str = ".sh",
    rc: str | None = None,
    inp: Collection[StrPath] | StrPath = (),
    env: Collection[str] | str = (),
    out: Collection[StrPath] | StrPath = (),
    vol: Collection[StrPath] | StrPath = (),
    onchange: str | None = None,
    complete: str | None = None,
    optional: bool = False,
    resources: dict[str, int] | str | None = None,
    duration: float | None = None,
) -> StepInfo:
    """Submit a SLURM job script.

    The following filename conventions are used in the given working directory:

    - `slurmjob{ext}` is the job script to be submitted.
    - `slurmjob.log` is StepUp Queue's log file keeping track of the job's status.
    - `slurmjob.out` is the job's output file (written by SLURM).
    - `slurmjob.err` is the job's error file (written by SLURM).
    - `slurmjob.ret` is the job's return code (written by a wrapper script).

    Hence, you can only have one job script per working directory,
    and it is strongly recommended to use meaningful directory names.
    Within the directory, try to use as much as possible exactly the same file names for all jobs.

    When the step is executed, it will submit the job or skip this if it was done before.
    If submitted, the step will wait until the job is finished.
    If already finished, the step will essentially be a no-op.

    See `run()` documentation in StepUp Core for all optional arguments and return value.
    Note that the `inp`, `out` and `vol` arguments are extended
    with the files mentioned above and that any additional files you specify
    are interpreted relative to the working directory.

    Parameters
    ----------
    ext
        The filename extension of the jobscript.
        The full name is `f"slurmjob{ext}"`.
        Extensions `.log`, `.out`, `.err` and `.ret` are not allowed.
    rc
        A resource configuration to be executed before calling sbatch.
        This will be executed in the same shell, right before the sbatch command.
        For example, you can run `module swap cluster/something`
        or prepare other resources.
        If multiple instructions are needed, put them in a file, e.g. `rc.sh`
        and pass it here as `source rc.sh`.
        In this case, you usually also want to include `rc.sh` in the `inp` list.
    onchange
        Policy when the inputs of a previously submitted job have changed.
        Must be one of `"raise"`, `"resubmit"` or `"ignore"`.
        When not given, the environment variable `STEPUP_QUEUE_ONCHANGE` is used,
        with `"raise"` as default.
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
        The command is not used with `onchange="ignore"`,
        because that policy keeps the existing job anyway.

    Returns
    -------
    step_info
        The `StepInfo` of the `sq-sbatch-and-wait` step, as returned by `run()` in StepUp Core.

    Raises
    ------
    StepUpError
        When `ext` is `.log`, `.out`, `.err` or `.ret`,
        when `onchange` is not one of the policies above,
        or when `complete` is empty or only whitespace.
    """
    if ext == "":
        ext = ".sh"
    elif ext[0] != ".":
        ext = f".{ext}"
    if ext in [".log", ".out", ".err", ".ret"]:
        raise StepUpError(f"Invalid extension {ext}. The extension must not be .log, .out or .err.")
    cmd = "sq-sbatch-and-wait"
    if ext != ".sh":
        cmd += f" {ext}"
    if rc is not None:
        cmd += f" --rc={shlex.quote(rc)}"
    if onchange is not None:
        if onchange not in ONCHANGE_POLICIES:
            raise StepUpError(f"Invalid onchange policy {onchange}.")
        cmd += f" --onchange={onchange}"
    if complete is not None:
        if complete.strip() == "":
            raise StepUpError("The complete command must not be empty.")
        cmd += f" --complete={shlex.quote(complete)}"
    return run(
        cmd,
        inp=[f"slurmjob{ext}", *coerce_paths(inp)],
        env=env,
        out=["slurmjob.out", "slurmjob.err", "slurmjob.ret", *coerce_paths(out)],
        vol=["slurmjob.log", *coerce_paths(vol)],
        workdir=workdir,
        optional=optional,
        resources=resources,
        duration=duration,
    )
