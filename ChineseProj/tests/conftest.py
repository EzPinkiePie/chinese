"""Общие фикстуры для проверки меню в режиме, близком к сенсорному вводу."""

from __future__ import annotations

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QPushButton

from pi_menu.main_window import MainWindow


def find_push_button(root: QMainWindow, text: str) -> QPushButton | None:
    for btn in root.findChildren(QPushButton):
        if btn.text() == text:
            return btn
    return None


@pytest.fixture
def suppress_qmessage_box(monkeypatch: pytest.MonkeyPatch) -> None:
    """Убираем модальные окна, чтобы тесты не зависали (поведение действий всё равно вызывается)."""

    def _noop(*_args, **_kwargs):
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "information", _noop)
    monkeypatch.setattr(QMessageBox, "warning", _noop)
    monkeypatch.setattr(QMessageBox, "critical", _noop)


@pytest.fixture
def main_window(qtbot, qapp):  # noqa: ARG001 — qapp держит QApplication
    win = MainWindow()
    qtbot.addWidget(win)
    win.showNormal()
    qtbot.waitExposed(win)
    return win


def touch_tap(qtbot, widget: QPushButton) -> None:
    """Имитация касания: одиночный левый «щелчок» (как у многих тач-драйверов под X11/Wayland)."""
    qtbot.mouseClick(widget, Qt.MouseButton.LeftButton, delay=10)
