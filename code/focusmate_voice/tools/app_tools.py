import shutil
import subprocess
from pathlib import Path


def open_vscode(path: str | None = None) -> str:
    code_bin = shutil.which("code")

    if code_bin is None:
        return "VS Code não encontrado no PATH. Verifique se o comando 'code' está disponível no terminal."

    if path:
        expanded_path = str(Path(path).expanduser())
        subprocess.Popen([code_bin, "--reuse-window", expanded_path])
        return f"VS Code aberto em: {expanded_path}"

    subprocess.Popen([code_bin, "--reuse-window"])
    return "VS Code aberto."


def open_spotify() -> str:
    candidates = [
        ["spotify"],
        ["xdg-open", "https://open.spotify.com"]
    ]

    for cmd in candidates:
        try:
            subprocess.Popen(cmd)
            return "Spotify aberto."
        except FileNotFoundError:
            continue

    return "Não consegui abrir o Spotify localmente."