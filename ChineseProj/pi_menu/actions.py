"""
Заглушки действий меню. Подключите сюда вызовы ffmpeg, GPIO, сетевых скриптов и т.д.
"""
from __future__ import annotations

import logging

log = logging.getLogger(__name__)


def notify(action_id: str, label: str) -> None:
    """Единая точка входа для отладки и последующей замены на реальную логику."""
    log.info("Действие: %s (%s)", label, action_id)


# --- Ретранслятор ---
def relay_enable() -> None:
    notify("relay.enable", "Включение ретранслятора")


def relay_disable() -> None:
    notify("relay.disable", "Выключение ретранслятора")


def relay_change_frequency() -> None:
    notify("relay.freq", "Смена частоты")


# --- Видео ---
def video_wired() -> None:
    notify("video.wired", "Видео: проводное")


def video_wireless() -> None:
    notify("video.wireless", "Видео: беспроводное")


# --- Управление ---
def control_wired() -> None:
    notify("control.wired", "Управление проводное")


def control_wireless() -> None:
    notify("control.wireless", "Управление беспроводное")


# --- Трансляция ---
def broadcast_analog() -> None:
    notify("broadcast.analog", "Трансляция: аналоговое")


def broadcast_digital() -> None:
    notify("broadcast.digital", "Трансляция: цифровое")


# --- Поворот экрана (пример для xrandr / display_rotate в config.txt) ---
def rotation_landscape() -> None:
    notify("rotation.landscape", "Поворот: альбомная ориентация")


def rotation_portrait() -> None:
    notify("rotation.portrait", "Поворот: книжная ориентация")


def rotation_inverted() -> None:
    notify("rotation.inverted", "Поворот: перевёрнуто")


ACTION_MAP = {
    "relay.enable": relay_enable,
    "relay.disable": relay_disable,
    "relay.freq": relay_change_frequency,
    "video.wired": video_wired,
    "video.wireless": video_wireless,
    "control.wired": control_wired,
    "control.wireless": control_wireless,
    "broadcast.analog": broadcast_analog,
    "broadcast.digital": broadcast_digital,
    "rotation.landscape": rotation_landscape,
    "rotation.portrait": rotation_portrait,
    "rotation.inverted": rotation_inverted,
}
