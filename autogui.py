"""Auto-generate GUI from function type hints."""

from typing import get_args, get_origin

from PySide2.QtCore import Slot
from PySide2.QtWidgets import (
    QApplication,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


def example(a: int, b: str, c: list[int]):
    """Example function with typed parameters."""
    print(f"{a} {b}")


class GuiException(Exception):
    """Exception raised for GUI generation errors."""


def _list_converter(name, hint):
    """Return a function turning a comma-separated QLineEdit into a list.

    Only ``List[T]`` with a single element type is supported; each item is
    stripped and converted with ``T`` (for example ``int``).
    """
    item_types = get_args(hint)
    if get_origin(hint) is not list or len(item_types) != 1:
        raise GuiException(f"unknown argument type {hint}")
    item_type = item_types[0]

    def convert(widget):
        text = widget.text().strip()
        if not text:
            return []
        try:
            return [item_type(item.strip()) for item in text.split(",")]
        except ValueError as exc:
            raise GuiException(f"{name}: {exc}") from exc

    return convert


class autogui:
    """Auto-generate a GUI from function type hints."""

    def __init__(self, func):
        """Initialize autogui with a function."""
        print("read type hints, and make a gui to call function.")
        self.func = func
        self.app = QApplication([])
        self.window = QWidget()
        self.layout = QVBoxLayout()
        self.submit = QPushButton("call function")
        self.submit.clicked.connect(self.callFunction)
        self.widgets = []
        self.anames = []
        self.converters = []

        for name, t in func.__annotations__.items():
            if name == "return":
                continue
            self.anames.append(name)
            label = QLabel(f"{name}:")
            self.layout.addWidget(label)

            origin = get_origin(t)
            if origin is not None:
                # Handle generic types like List[int]
                widget = QLineEdit()
                widget.setPlaceholderText(f"Enter {name} (comma-separated)")
                converter = _list_converter(name, t)
            elif t == int or (isinstance(t, type) and issubclass(t, int)):
                widget = QSpinBox()
                converter = QSpinBox.value
            elif t == str or (isinstance(t, type) and issubclass(t, str)):
                widget = QLineEdit()
                widget.setPlaceholderText(f"Enter {name}")
                converter = QLineEdit.text
            else:
                raise GuiException(f"unknown argument type {t}")

            self.widgets.append(widget)
            self.converters.append(converter)
            self.layout.addWidget(widget)

        self.layout.addWidget(self.submit)
        self.window.setLayout(self.layout)

        print(dir(func.__annotations__))

    @Slot()
    def callFunction(self):
        """Call the wrapped function with widget values."""
        args = [
            convert(widget) for widget, convert in zip(self.widgets, self.converters)
        ]
        self.func(*args)

    def run(self):
        """Show the window and run the application."""
        self.window.show()
        return self.app.exec_()


if __name__ == "__main__":
    gui = autogui(example)
    gui.run()
