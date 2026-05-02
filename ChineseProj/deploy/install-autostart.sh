#!/usr/bin/env bash
# Установка автозапуска меню при входе в графическую сессию Ubuntu на Raspberry Pi.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${ROOT}/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  PYTHON="$(command -v python3)"
fi
mkdir -p "${HOME}/.config/autostart"
DESKTOP="${HOME}/.config/autostart/pi-menu-autostart.desktop"
cat >"${DESKTOP}" <<EOF
[Desktop Entry]
Type=Application
Name=Pi Touch Menu (автозапуск)
Comment=Сенсорное меню управления
X-GNOME-Autostart-enabled=true
Exec=${PYTHON} ${ROOT}/run_menu.py
Hidden=false
NoDisplay=false
EOF
echo "Запись создана: ${DESKTOP}"
echo "Перезайдите в сеанс или выполните перезагрузку, чтобы проверить автозапуск."
