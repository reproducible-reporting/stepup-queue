# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Fixtures for testing StepUp Queue."""

import pytest

pytest_plugins = ("stepup.core.pytest",)


@pytest.fixture(autouse=True)
def _unset_stepup_debug(monkeypatch: pytest.MonkeyPatch):
    """Pin `STEPUP_DEBUG` off, because unit tests inherit the developer's environment.

    With `STEPUP_DEBUG` set, a console script raises a `ReportedError` again
    instead of reporting it as a message, and `.envrc` sets it.
    Tests that exercise the debug path set the variable themselves.
    """
    monkeypatch.delenv("STEPUP_DEBUG", raising=False)
