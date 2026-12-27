"""Tests for autogui: forms built from type hints, and calling the function."""

import pytest
from PySide2.QtCore import Qt
from PySide2.QtTest import QTest
from PySide2.QtWidgets import QLabel, QLineEdit, QPushButton, QSpinBox

import autogui as autogui_module
from autogui import GuiException, autogui, example


def _layout_widgets(gui):
    layout = gui.layout
    return [layout.itemAt(i).widget() for i in range(layout.count())]


def test_gui_exception_is_exception():
    assert issubclass(GuiException, Exception)
    assert str(GuiException("test error message")) == "test error message"


def test_example_prints_its_scalar_arguments(capsys):
    example(3, "abc", [1, 2])
    assert capsys.readouterr().out == "3 abc\n"


def test_form_has_a_label_and_widget_per_parameter(shared_app):
    def func(count: int, name: str, values: list[int]) -> None:
        pass

    gui = autogui(func)
    widgets = _layout_widgets(gui)
    assert [type(w) for w in widgets] == [
        QLabel,
        QSpinBox,
        QLabel,
        QLineEdit,
        QLabel,
        QLineEdit,
        QPushButton,
    ]
    assert [w.text() for w in widgets if isinstance(w, QLabel)] == [
        "count:",
        "name:",
        "values:",
    ]
    assert widgets[3].placeholderText() == "Enter name"
    assert widgets[5].placeholderText() == "Enter values (comma-separated)"
    assert widgets[-1].text() == "call function"
    # The return annotation is not a parameter.
    assert gui.anames == ["count", "name", "values"]
    assert gui.window.layout() is gui.layout


def test_int_and_str_subclasses_get_matching_widgets(shared_app):
    class Flag(int):
        pass

    class Path(str):
        pass

    gui = autogui(lambda: None)
    assert gui.widgets == []

    def func(flag: Flag, path: Path):
        pass

    gui = autogui(func)
    assert [type(w) for w in gui.widgets] == [QSpinBox, QLineEdit]


@pytest.mark.parametrize("hint", [float, bytes, dict[str, int], list[int, str]])
def test_unsupported_hint_raises(shared_app, hint):
    def func(x):
        pass

    func.__annotations__ = {"x": hint}
    with pytest.raises(GuiException, match="unknown argument type"):
        autogui(func)


def test_clicking_the_button_calls_the_function_with_the_form_values(shared_app):
    calls = []

    def func(count: int, name: str, values: list[int]):
        calls.append((count, name, values))

    gui = autogui(func)
    spin, name_edit, values_edit = gui.widgets
    spin.setValue(42)
    QTest.keyClicks(name_edit, "widget")
    values_edit.setText(" 1, 2 ,30")
    QTest.mouseClick(gui.submit, Qt.LeftButton)
    assert calls == [(42, "widget", [1, 2, 30])]


def test_empty_list_field_gives_an_empty_list(shared_app):
    calls = []

    def func(values: list[str]):
        calls.append(values)

    gui = autogui(func)
    gui.callFunction()
    gui.widgets[0].setText("a, b")
    gui.callFunction()
    assert calls == [[], ["a", "b"]]


def test_list_hint_needs_exactly_one_item_type(shared_app):
    def func(values: tuple[int, int]):
        pass

    with pytest.raises(GuiException, match="unknown argument type"):
        autogui(func)


def test_bad_list_item_raises_with_the_parameter_name(shared_app):
    def func(values: list[int]):
        pass

    gui = autogui(func)
    gui.widgets[0].setText("1, two")
    with pytest.raises(GuiException, match="^values: "):
        gui.callFunction()


def test_run_shows_the_window_and_returns_the_event_loop_status(qapp, monkeypatch):
    class App:
        def __init__(self, argv):
            assert argv == []

        def exec_(self):
            self.window_visible = gui.window.isVisible()
            return 3

    monkeypatch.setattr(autogui_module, "QApplication", App)

    def func(a: int):
        pass

    gui = autogui(func)
    assert not gui.window.isVisible()
    assert gui.run() == 3
    assert gui.app.window_visible
    gui.window.close()
