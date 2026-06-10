import time

import pyautogui

from focusmate_voice.tools.gui_app_tools import (
    open_app_by_desktop_search,
    capture_screen,
)


def open_spotify_playlist(search_query: str) -> str:
    """
    Abre o Spotify desktop e pesquisa uma playlist/música de acordo com o pedido do usuário.
    Não depende de PATH, Flatpak ou autenticação via API.
    """
    query = normalize_spotify_query(search_query)

    messages = []

    messages.append(open_app_by_desktop_search("spotify", wait_seconds=5.0))

    # Tempo extra para o app aparecer e receber foco.
    time.sleep(2.0)

    # Atalhos ajustados para o seu Spotify.
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.5)

    pyautogui.hotkey("ctrl", "k")
    time.sleep(0.5)

    pyautogui.write(query, interval=0.04)
    time.sleep(1.5)

    pyautogui.hotkey("shift", "enter")
    time.sleep(1.0)

    pyautogui.press("enter")
    time.sleep(1.0)

    try:
        screenshot_path = capture_screen("spotify")
        messages.append(f"Screenshot salva em: {screenshot_path}")
    except Exception as exc:
        messages.append(f"Não consegui capturar screenshot: {exc}")

    # Retorno técnico. O orquestrador decide o que será falado.
    return " ".join(messages)


def normalize_spotify_query(search_query: str) -> str:
    query = search_query.strip()

    if not query:
        return "playlist foco estudo"

    lowered = query.lower()

    # Se o usuário disser só "foco", fazemos uma busca mais natural.
    if lowered in {"foco", "estudo", "concentração", "concentracao"}:
        return f"playlist {query} estudo"

    # Se já veio algo como "playlist vibes nyc", mantém.
    if lowered.startswith("playlist "):
        return query

    # Caso geral: busca playlist com o termo pedido.
    return f"playlist {query}"