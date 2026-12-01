<!--
SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
SPDX-License-Identifier: LGPL-3.0-or-later
-->

# Test Structure

The test suite uses the test infrastructure of StepUp Core.
[Testing an Extension](https://reproducible-reporting.github.io/stepup-core/extending/testing/)
describes it completely.
With a checkout of StepUp Core next to this repository,
the same page is `../stepup-core/docs/extending/testing.md`,
relative to the root of this repository.
This file only adds what is specific to StepUp Queue.

These are pure unit tests.
No SLURM cluster is needed to run them,
because everything that would talk to the scheduler is exercised through parsing
and file-format checks rather than through live `sbatch` or `sacct` calls.

## Platforms

The suite also runs on Windows, see `docs/development.md`,
to test that the package follows the path and text file conventions of StepUp Core.
`tests/test_sbatch.py` is skipped with `pytest.importorskip("fcntl")`,
because `sq-sbatch-and-wait` needs the `fcntl` lock and only supports POSIX systems.
The skip tests for `fcntl`, not for a failing import of `stepup.queue.sbatch`,
so that a broken import of that module still fails on Linux.
