# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Tests for coding conventions that ruff cannot express.

See the `__all__` section in `CLAUDE.md` for the convention these tests enforce.
"""

from stepup.core.pytest import ConventionTests


class TestConventions(ConventionTests):
    package = "stepup.queue"
    # The job directory is the subject of the step, not an option, so it is positional.
    api_exceptions = ("sbatch.workdir",)
