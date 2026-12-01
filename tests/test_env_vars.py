# SPDX-FileCopyrightText: 2025 Toon Verstraelen <Toon.Verstraelen@UGent.be>
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Tests for stepup.queue.env_vars."""

import re

import pytest

from stepup.core.exceptions import ConfigError, StepUpError
from stepup.core.path import Path
from stepup.core.pytest import EnvVarTests, run_stepup_config
from stepup.queue.env_vars import non_negative_int, onchange_policy, read_env_var


class TestEnvVars(EnvVarTests):
    package = "stepup.queue"
    title = "StepUp Queue"


@pytest.mark.parametrize("value", ["raise", "resubmit", "ignore"])
def test_onchange_policy(value):
    assert onchange_policy(value) == value


@pytest.mark.parametrize("value", ["", "Raise", "whatever"])
def test_onchange_policy_invalid(value):
    with pytest.raises(StepUpError, match="must be one of raise, resubmit, ignore"):
        onchange_policy(value)


@pytest.mark.parametrize(("value", "expected"), [("0", 0), ("30", 30)])
def test_non_negative_int(value, expected):
    assert non_negative_int(value) == expected


@pytest.mark.parametrize(
    ("value", "message"),
    [("-1", "must not be negative: '-1'"), ("1.5", "not an integer: '1.5'"), ("", "not an")],
)
def test_non_negative_int_invalid(value, message):
    with pytest.raises(StepUpError, match=re.escape(message)):
        non_negative_int(value)


def test_read_env_var_default(monkeypatch):
    monkeypatch.delenv("STEPUP_QUEUE_POLLING_MIN", raising=False)
    assert read_env_var("STEPUP_QUEUE_POLLING_MIN", "10") == 10


def test_read_env_var_set(monkeypatch):
    monkeypatch.setenv("STEPUP_QUEUE_POLLING_MIN", "3")
    assert read_env_var("STEPUP_QUEUE_POLLING_MIN", "10") == 3


def test_read_env_var_without_validator(monkeypatch):
    monkeypatch.setenv("STEPUP_QUEUE_SACCT_START_TIME", "now-4days")
    assert read_env_var("STEPUP_QUEUE_SACCT_START_TIME", "now-7days") == "now-4days"


def test_read_env_var_invalid(monkeypatch):
    monkeypatch.setenv("STEPUP_QUEUE_POLLING_MIN", "-3")
    with pytest.raises(
        ConfigError, match="Invalid value of STEPUP_QUEUE_POLLING_MIN: must not be negative"
    ):
        read_env_var("STEPUP_QUEUE_POLLING_MIN", "10")


def test_read_env_var_unregistered():
    with pytest.raises(KeyError):
        read_env_var("STEPUP_QUEUE_UNKNOWN", "")


def test_stepup_config(path_tmp: Path):
    cp = run_stepup_config(path_tmp, {"STEPUP_QUEUE_ONCHANGE": "ignore"})
    assert cp.returncode == 0, cp.stdout + cp.stderr
    assert '# StepUp Queue environment variables:\n#   STEPUP_QUEUE_ONCHANGE = "ignore"\n' in (
        cp.stdout
    )
    assert "ERROR" not in cp.stdout


def test_stepup_config_invalid(path_tmp: Path):
    cp = run_stepup_config(path_tmp, {"STEPUP_QUEUE_ONCHANGE": "whatever"})
    assert cp.returncode != 0
    assert (
        '#   STEPUP_QUEUE_ONCHANGE = "whatever"  '
        "<-- ERROR: must be one of raise, resubmit, ignore, got 'whatever'\n"
    ) in cp.stdout
