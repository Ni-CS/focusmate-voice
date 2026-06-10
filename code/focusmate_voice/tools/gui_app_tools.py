import time
from pathlib import Path

import pyautogui

from focusmate_voice.config.settings import STATE_DIR


pyautogui.PAUSE = 0.2


def open_app_by_desktop_search(app_name: str, wait_seconds: float = 3.0) -> str:
    """
    Abre um aplicativo pela busca do ambiente gráfico.
    Usado como fallback genérico para apps instalados via Flatpak, Snap ou .deb.

    Observação:
    Em GNOME/Ubuntu, a tecla Super abre a busca do sistema. A função usa delays
    maiores porque automação de GUI depende de foco.
    """
    # Tenta sair de qualquer modo de edição/atalho antes de abrir a busca.
    pyautogui.press("esc")
    time.sleep(0.5)

    # Abre a busca/overview do sistema.
    pyautogui.hotkey('winleft')
    time.sleep(1.5)

    # Digita o nome do app na busca do sistema.
    pyautogui.write(app_name, interval=0.05)
    time.sleep(1.0)

    # Confirma o primeiro resultado.
    pyautogui.press("enter")
    time.sleep(wait_seconds)

    return f"Tentei abrir o aplicativo pela busca do sistema: {app_name}"


def capture_screen(label: str = "screen") -> Path:
    screenshots_dir = STATE_DIR / "screenshots"
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    path = screenshots_dir / f"{label}_{int(time.time())}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(path)

    return path


def click_center_of_screen() -> str:
    width, height = pyautogui.size()
    pyautogui.click(width // 2, height // 2)
    return "Cliquei no centro da tela."


def type_text(text: str) -> str:
    pyautogui.write(text, interval=0.02)
    return f"Digitei: {text}"


def press_key(key: str) -> str:
    pyautogui.press(key)
    return f"Pressionei a tecla: {key}"


def hotkey(*keys: str) -> str:
    pyautogui.hotkey(*keys)
    return f"Atalho executado: {' + '.join(keys)}"