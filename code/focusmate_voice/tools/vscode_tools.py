import shutil
import subprocess
from pathlib import Path


def open_vscode(path: Path | str) -> str:
    code_bin = shutil.which("code")

    if code_bin is None:
        return "VS Code não encontrado no PATH."

    expanded_path = str(Path(path).expanduser())
    subprocess.Popen([code_bin, "--reuse-window", expanded_path])

    return f"VS Code aberto em: {expanded_path}"