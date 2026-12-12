"""The two desktop scenarios every guiro SDK shows (guiro's docs/testing.md):
gnome-calculator through accessibility, kesl-gui through the Qt probe.

    pytest examples/test_desktop.py      # in the graphical session

A test is skipped where its application is not installed, and under
``--guiro-fixture`` (a recorded tree has no applications to launch).
``KESL_GUI`` names the kesl-gui binary if it is not in the usual place.
"""

from __future__ import annotations

import os
import shutil

import pytest

import guiro as hg
from guiro.pytest_plugin import AppFactory

KESL_GUI = os.environ.get("KESL_GUI", "/opt/kaspersky/kesl/libexec/kesl-gui")


@pytest.fixture
def desktop(guiro: hg.Guiro, guiro_app: AppFactory) -> AppFactory:
    if guiro.fixture:
        pytest.skip("a desktop scenario: run it without --guiro-fixture")
    return guiro_app


@pytest.mark.skipif(shutil.which("gnome-calculator") is None, reason="gnome-calculator is not installed")
def test_calculator_multiplies(desktop: AppFactory) -> None:
    app = desktop("gnome-calculator")
    for key in ["1", "7", "×", "2", "3", "="]:
        app.locator(f'button[name="{key}"]').invoke()
    app.locator('edit[value~="391"]').wait()


@pytest.mark.skipif(not os.path.exists(KESL_GUI), reason=f"no kesl-gui at {KESL_GUI} (set KESL_GUI)")
def test_kesl_gui_view_opens_protection_center(desktop: AppFactory) -> None:
    app = desktop(KESL_GUI, probe="qt5", timeout=20_000)
    app.locator('*[name="View"]').invoke()
    page = app.locator('*[name="Protection Center"]').wait(timeout=10_000)
    assert page["name"] == "Protection Center"
