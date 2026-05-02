#!/usr/bin/env python3
"""
Точка входа: полноэкранное сенсорное меню для Raspberry Pi / Ubuntu.
"""
from __future__ import annotations

import argparse
import logging
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from pi_menu.main_window import MainWindow


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiosk menu for Raspberry Pi")
    parser.add_argument(
        "--windowed",
        action="store_true",
        help="Оконный режим вместо полного экрана (удобно на ПК для разработки)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Подробный лог в консоль",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    app = QApplication(sys.argv)
    app.setApplicationName("PiMenu")

    win = MainWindow()
    if args.windowed:
        win.show()
    else:
        win.showFullScreen()
        # Жесты не мешают; для киоска можно отключить выход по Alt+F4 на уровне оконного менеджера

    win.setWindowFlag(Qt.WindowType.FramelessWindowHint, not args.windowed)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
