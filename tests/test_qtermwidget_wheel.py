"""Tests of the installed wheel: bbt runs them in a fresh environment, never on the source tree."""

import json
import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import PySide6  # noqa: E402
from PySide6.QtCore import QEventLoop, QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import pyside6_qtermwidget  # noqa: E402

PACKAGE = Path(pyside6_qtermwidget.__file__).parent


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def terminal(app):
    widget = pyside6_qtermwidget.QTermWidget(0)  # 0: do not start a shell yet
    yield widget
    widget.close()
    widget.deleteLater()
    app.processEvents()


def test_module_has_class():
    assert hasattr(pyside6_qtermwidget, "QTermWidget")


def test_runs_on_the_pyside_series_it_was_built_for():
    info = json.loads((PACKAGE / "pyside6_qtermwidget.binding.json").read_text())
    built = tuple(int(part) for part in info["pyside_version"].split(".")[:3])
    running = tuple(int(part) for part in PySide6.__version__.split(".")[:3])
    assert running[:2] == built[:2] and running >= built


def test_stub_file_is_installed():
    assert "class QTermWidget(" in (PACKAGE / "pyside6_qtermwidget.pyi").read_text()


def test_packaged_color_schemes(terminal):
    assert "WhiteOnBlack" in terminal.availableColorSchemes()
    terminal.setColorScheme("WhiteOnBlack")


@pytest.mark.parametrize("name", ["default", "linux", "macbook", "solaris", "vt420pc"])
def test_packaged_key_bindings(terminal, name):
    # loaded from the package's kb-layouts by name; availableKeyBindings() lists only the
    # directory compiled into libqtermwidget6, which does not exist where the wheel is installed
    terminal.setKeyBindings(name)
    assert terminal.keyBindings() == name


def test_is_a_qwidget(terminal):
    from PySide6.QtWidgets import QWidget

    assert isinstance(terminal, QWidget)
    terminal.resize(400, 300)
    terminal.show()
    assert terminal.isVisible()


@pytest.mark.skipif(not Path("/bin/sh").exists(), reason="needs /bin/sh and a pty")
def test_shell_output_reaches_python(terminal):
    received = []
    loop = QEventLoop()
    terminal.receivedData.connect(received.append)
    terminal.finished.connect(loop.quit)
    QTimer.singleShot(15000, loop.quit)
    terminal.setShellProgram("/bin/sh")
    terminal.setArgs(["-c", "echo pyside6-qtermwidget-$((40 + 2))"])
    terminal.startShellProgram()
    loop.exec()
    assert "pyside6-qtermwidget-42" in "".join(received)


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")
def test_finished_is_emitted_when_the_shell_exits(terminal):
    finished = []
    loop = QEventLoop()
    terminal.finished.connect(lambda: (finished.append(True), loop.quit()))
    QTimer.singleShot(15000, loop.quit)
    terminal.setShellProgram("/bin/sh")
    terminal.setArgs(["-c", "exit 0"])
    terminal.startShellProgram()
    loop.exec()
    assert finished
