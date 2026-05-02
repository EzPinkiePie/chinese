from __future__ import annotations

import logging
from collections.abc import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from pi_menu.actions import ACTION_MAP

log = logging.getLogger(__name__)


def _base_font() -> QFont:
    f = QFont()
    f.setPointSize(18)
    f.setBold(True)
    return f


def _title_font() -> QFont:
    f = QFont()
    f.setPointSize(22)
    f.setBold(True)
    return f


class MenuPage(QWidget):
    """Страница: заголовок + список кнопок + «Назад»."""

    def __init__(
        self,
        title: str,
        items: list[tuple[str, str | Callable[[], None]]],
        on_back: Callable[[], None],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._on_back = on_back

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(16)

        header = QHBoxLayout()
        back_btn = QPushButton("← Назад")
        back_btn.setFont(_base_font())
        back_btn.setMinimumHeight(56)
        back_btn.clicked.connect(on_back)
        header.addWidget(back_btn)
        header.addStretch()

        title_lbl = QLabel(title)
        title_lbl.setFont(_title_font())
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(title_lbl, stretch=1)
        header.addStretch()
        outer.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        inner = QWidget()
        grid = QVBoxLayout(inner)
        grid.setSpacing(12)

        for label, target in items:
            btn = QPushButton(label)
            btn.setFont(_base_font())
            btn.setMinimumHeight(64)
            if isinstance(target, str):
                aid = target

                def make_handler(action_id: str) -> Callable[[], None]:
                    def handler() -> None:
                        self._run_action(action_id, label)

                    return handler

                btn.clicked.connect(make_handler(aid))
            else:
                btn.clicked.connect(target)
            grid.addWidget(btn)

        grid.addStretch()
        scroll.setWidget(inner)
        outer.addWidget(scroll, stretch=1)

    def _run_action(self, action_id: str, label: str) -> None:
        fn = ACTION_MAP.get(action_id)
        if fn is None:
            log.warning("Неизвестное действие: %s", action_id)
            QMessageBox.warning(self, "Внимание", f"Действие не настроено:\n{label}")
            return
        try:
            fn()
        except Exception:
            log.exception("Ошибка действия %s", action_id)
            QMessageBox.critical(self, "Ошибка", f"Не удалось выполнить:\n{label}")
            return
        QMessageBox.information(self, "Готово", f"Выполнено:\n{label}")


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Панель управления")
        self.setMinimumSize(480, 320)

        central = QWidget()
        self.setCentralWidget(central)
        self._stack_layout = QVBoxLayout(central)
        self._stack_layout.setContentsMargins(0, 0, 0, 0)

        self._pages: list[QWidget] = []
        self._show_main()

    def _clear_stack(self) -> None:
        while self._stack_layout.count():
            item = self._stack_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)

    def _push(self, page: QWidget) -> None:
        self._clear_stack()
        self._stack_layout.addWidget(page)

    def _pop_main(self) -> None:
        self._show_main()

    def _show_main(self) -> None:
        items: list[tuple[str, str | Callable[[], None]]] = [
            ("Ретранслятор видео", lambda: self._open_video_relay_branch()),
            ("Управление", lambda: self._open_control_branch()),
            ("Управление поворота", lambda: self._open_rotation_branch()),
        ]
        page = MenuPage("Основное меню", items, on_back=self._exit_app)
        # На корневом экране скрываем «Назад» — заменим на «Выход»
        self._decorate_root_page(page)
        self._push(page)

    def _decorate_root_page(self, page: MenuPage) -> None:
        for child in page.findChildren(QPushButton):
            if child.text() == "← Назад":
                child.setText("Выход")
                try:
                    child.clicked.disconnect()
                except TypeError:
                    pass
                child.clicked.connect(self._exit_app)
                break

    def _exit_app(self) -> None:
        QApplication.quit()

    def _open_video_relay_branch(self) -> None:
        items = [
            ("Ретранслятор", lambda: self._open_relay_submenu()),
            ("Видео", lambda: self._open_video_submenu()),
            ("Транслация", lambda: self._open_broadcast_submenu()),
        ]
        self._push(MenuPage("Ретранслятор видео", items, self._pop_main))

    def _open_relay_submenu(self) -> None:
        items = [
            ("Включение", "relay.enable"),
            ("Выключение", "relay.disable"),
            ("Смена частоты", "relay.freq"),
        ]
        self._push(MenuPage("Ретранслятор", items, self._open_video_relay_branch))

    def _open_video_submenu(self) -> None:
        items = [
            ("Проводное", "video.wired"),
            ("Беспроводное", "video.wireless"),
        ]
        self._push(MenuPage("Видео", items, self._open_video_relay_branch))

    def _open_broadcast_submenu(self) -> None:
        items = [
            ("Аналоговое", "broadcast.analog"),
            ("Цифровое", "broadcast.digital"),
        ]
        self._push(MenuPage("Транслация", items, self._open_video_relay_branch))

    def _open_control_branch(self) -> None:
        items = [
            ("Управление проводное", "control.wired"),
            ("Управление беспроводное", "control.wireless"),
        ]
        self._push(MenuPage("Управление", items, self._pop_main))

    def _open_rotation_branch(self) -> None:
        items = [
            ("Альбомная ориентация", "rotation.landscape"),
            ("Книжная ориентация", "rotation.portrait"),
            ("Перевёрнуто (180°)", "rotation.inverted"),
        ]
        self._push(MenuPage("Управление поворота", items, self._pop_main))
