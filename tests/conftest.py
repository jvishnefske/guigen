"""Run the real PySide2 widgets on Qt's offscreen platform.

autogui() creates its own QApplication; Qt allows only one per process, so the
tests hand it the shared instance instead.
"""

import os
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide2.QtWidgets import QApplication

import autogui as autogui_module


@pytest.fixture(scope="session")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def shared_app(qapp, monkeypatch):
    monkeypatch.setattr(autogui_module, "QApplication", lambda argv: qapp)
    return qapp
