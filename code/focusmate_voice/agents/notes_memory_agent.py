from dataclasses import dataclass
from pathlib import Path
import re

from focusmate_voice.config.settings import SESSIONS_DIR, DEFAULT_MAX_PREVIOUS_NOTES
from focusmate_voice.tools.markdown_tools import (
    extract_section,
    get_checked_tasks,
)


@dataclass
class PreviousNotesContext:
    found_paths: list[Path]
    useful_summary: str | None
    has_useful_content: bool


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def find_previous_notes(
    topic: str,
    max_notes: int = DEFAULT_MAX_PREVIOUS_NOTES,
) -> list[Path]:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    topic_slug = normalize_text(topic)
    topic_words = set(topic_slug.split("_"))

    candidates = []

    for path in SESSIONS_DIR.glob("*.md"):
        file_slug = normalize_text(path.stem)
        file_words = set(file_slug.split("_"))

        direct_match = topic_slug in file_slug
        word_overlap = len(topic_words.intersection(file_words)) >= max(1, min(2, len(topic_words)))

        if direct_match or word_overlap:
            candidates.append(path)

    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[:max_notes]


def clean_section_text(text: str, max_chars: int = 700) -> str:
    text = text.strip()

    if not text:
        return ""

    # Evita carregar blocos enormes de notas antigas para dentro da nota nova.
    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + "..."

    return text


def build_previous_notes_context(
    topic: str,
    max_notes: int = DEFAULT_MAX_PREVIOUS_NOTES,
) -> PreviousNotesContext:
    paths = find_previous_notes(topic, max_notes=max_notes)
    useful_blocks = []

    for path in paths:
        try:
            content = path.read_text(encoding="utf-8")
        except Exception:
            continue

        first_line = content.splitlines()[0] if content.splitlines() else path.stem
        title = first_line.replace("#", "").strip()

        resumo = clean_section_text(extract_section(content, "Resumo final"))
        proximos = clean_section_text(extract_section(content, "Próximos passos"))
        duvidas = clean_section_text(extract_section(content, "Dúvidas"))
        anotacoes = clean_section_text(extract_section(content, "Anotações durante a sessão"))
        checked_tasks = get_checked_tasks(content)

        parts = []

        if resumo:
            parts.append(f"Resumo anterior: {resumo}")

        if anotacoes:
            parts.append(f"Anotações anteriores: {anotacoes}")

        if duvidas:
            parts.append(f"Dúvidas anteriores: {duvidas}")

        if proximos:
            parts.append(f"Próximos passos anteriores: {proximos}")

        if checked_tasks:
            compact_tasks = "; ".join(checked_tasks[:5])
            parts.append(f"Tarefas concluídas anteriormente: {compact_tasks}")

        if parts:
            useful_blocks.append(f"Nota: {title}\n" + "\n".join(parts))

    if not useful_blocks:
        return PreviousNotesContext(
            found_paths=paths,
            useful_summary=None,
            has_useful_content=False,
        )

    return PreviousNotesContext(
        found_paths=paths,
        useful_summary="\n\n".join(useful_blocks),
        has_useful_content=True,
    )