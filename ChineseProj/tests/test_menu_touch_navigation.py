"""
Тесты работоспособности меню при вводе, эквивалентном сенсорному.

На Raspberry Pi с Ubuntu тачскрин часто представлен как указатель мыши с левой кнопкой;
Qt получает QMouseEvent, а не QTouchEvent. Поэтому основная проверка — последовательные
«тапы» через qtbot.mouseClick по крупным QPushButton.

Дополнительно проверяются минимальные высоты кнопок как запас по размеру зоны касания.
"""

from __future__ import annotations

import pytest
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtWidgets import QApplication, QMessageBox

import pi_menu.main_window as main_window_module
from pi_menu.main_window import MainWindow

from .conftest import find_push_button, touch_tap


@pytest.mark.parametrize(
    "label",
    (
        "Ретранслятор видео",
        "Управление",
        "Управление поворота",
    ),
)
def test_main_menu_entries_exist(main_window, qtbot, label: str) -> None:
    btn = find_push_button(main_window, label)
    assert btn is not None, f"Нет кнопки «{label}»"
    assert btn.minimumHeight() >= 56
    touch_tap(qtbot, btn)


def test_navigation_relay_video_branch_and_back(main_window, qtbot) -> None:
    touch_tap(qtbot, find_push_button(main_window, "Ретранслятор видео"))

    assert find_push_button(main_window, "Ретранслятор") is not None
    touch_tap(qtbot, find_push_button(main_window, "Ретранслятор"))

    back = find_push_button(main_window, "← Назад")
    assert back is not None
    touch_tap(qtbot, back)

    # Уровень «Ретранслятор видео»: пункты Ретранслятор / Видео / Транслация (не текст кнопки заголовка)
    assert find_push_button(main_window, "Видео") is not None
    touch_tap(qtbot, find_push_button(main_window, "← Назад"))
    assert find_push_button(main_window, "Ретранслятор видео") is not None


def test_navigation_control_branch(main_window, qtbot, suppress_qmessage_box) -> None:
    touch_tap(qtbot, find_push_button(main_window, "Управление"))
    wired = find_push_button(main_window, "Управление проводное")
    assert wired is not None
    assert wired.minimumHeight() >= 56
    touch_tap(qtbot, wired)

    touch_tap(qtbot, find_push_button(main_window, "← Назад"))
    assert find_push_button(main_window, "Управление") is not None


@pytest.mark.parametrize(
    ("path", "leaf"),
    [
        (["Ретранслятор видео", "Ретранслятор", "Включение"], "relay.enable"),
        (["Ретранслятор видео", "Видео", "Проводное"], "video.wired"),
        (["Ретранслятор видео", "Транслация", "Цифровое"], "broadcast.digital"),
        (["Управление поворота", "Книжная ориентация"], "rotation.portrait"),
    ],
)
def test_leaf_action_invokes_handler(
    main_window,
    qtbot,
    suppress_qmessage_box,
    monkeypatch: pytest.MonkeyPatch,
    path: list[str],
    leaf: str,
) -> None:
    called: list[str] = []

    def spy():
        called.append(leaf)

    monkeypatch.setattr(
        main_window_module,
        "ACTION_MAP",
        {**main_window_module.ACTION_MAP, leaf: spy},
    )

    for i, label in enumerate(path):
        btn = find_push_button(main_window, label)
        assert btn is not None, f"Шаг {i}: нет «{label}»"
        touch_tap(qtbot, btn)

    assert called == [leaf]


def test_exit_button_invokes_quit(qtbot, monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверка тапа по «Выход»: вызывается QApplication.quit (без полного teardown сессии pytest-qt)."""
    calls: list[int] = []

    def record_quit() -> None:
        calls.append(1)

    monkeypatch.setattr(QApplication, "quit", staticmethod(record_quit))

    win = MainWindow()
    qtbot.addWidget(win)
    win.showNormal()
    qtbot.waitExposed(win)
    exit_btn = find_push_button(win, "Выход")
    assert exit_btn is not None

    touch_tap(qtbot, exit_btn)
    assert calls == [1]


def test_menu_buttons_meet_minimum_touch_height(main_window, qtbot) -> None:
    """Целевые размеры под палец: высота основных пунктов не ниже заданной в коде."""
    min_expected = 64
    for label in ("Ретранслятор видео", "Управление", "Управление поворота"):
        btn = find_push_button(main_window, label)
        assert btn.minimumHeight() >= min_expected

    touch_tap(qtbot, find_push_button(main_window, "Ретранслятор видео"))
    for label in ("Ретранслятор", "Видео", "Транслация"):
        assert find_push_button(main_window, label).minimumHeight() >= min_expected


def test_success_feedback_dialog_non_modal_can_be_closed_with_tap(
    qtbot,
    qapp,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Реальный QMessageBox.information блокирует цикл событий и в тесте создаёт взаимную блокировку.
    Подменяем на немодальный диалог: имитируем показ ответа после «тапа» и закрытие вторым тапом.
    """

    def non_blocking_information(parent, title: str, text: str):
        box = QMessageBox(parent)
        box.setWindowTitle(title)
        box.setText(text)
        box.setIcon(QMessageBox.Icon.Information)
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        box.setModal(False)
        box.show()
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "information", non_blocking_information)

    win = MainWindow()
    qtbot.addWidget(win)
    win.showNormal()
    qtbot.waitExposed(win)

    touch_tap(qtbot, find_push_button(win, "Управление"))
    touch_tap(qtbot, find_push_button(win, "Управление проводное"))

    box = None
    for w in qapp.topLevelWidgets():
        if isinstance(w, QMessageBox) and w.isVisible():
            box = w
            break
    assert box is not None, "QMessageBox не появился"

    buttons = box.buttons()
    assert buttons, "Нет кнопок в диалоге"
    touch_tap(qtbot, buttons[0])

    qtbot.waitUntil(lambda: not box.isVisible(), timeout=2000)


def test_drag_then_release_triggers_click(
    main_window,
    qtbot,
    suppress_qmessage_box,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Жест «слегка сместить палец и отпустить» по центру кнопки — всё равно должно дать click."""
    called: list[int] = []

    def spy() -> None:
        called.append(1)

    monkeypatch.setattr(
        main_window_module,
        "ACTION_MAP",
        {**main_window_module.ACTION_MAP, "control.wireless": spy},
    )

    touch_tap(qtbot, find_push_button(main_window, "Управление"))
    btn = find_push_button(main_window, "Управление беспроводное")
    assert btn is not None

    center = btn.rect().center()
    end = QPoint(center.x() + 8, center.y())
    qtbot.mousePress(btn, Qt.MouseButton.LeftButton, pos=center)
    qtbot.mouseMove(btn, pos=end)
    qtbot.mouseRelease(btn, Qt.MouseButton.LeftButton, pos=end)

    assert called == [1]
