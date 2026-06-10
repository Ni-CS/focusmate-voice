from pathlib import Path
from datetime import datetime
import re
import uuid

from focusmate_voice.config.settings import SESSIONS_DIR
from focusmate_voice.schemas.study_plan import StudyPlan
from focusmate_voice.tools.markdown_tools import (
    append_to_section,
    replace_section_text,
    update_status_line,
)


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE)
    value = re.sub(r"\s+", "_", value)
    value = re.sub(r"_+", "_", value)
    return value[:80].strip("_") or "sessao_estudo"


def create_study_note_from_plan(plan: StudyPlan) -> tuple[str, Path]:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    safe_topic = slugify(plan.topic)
    file_path = SESSIONS_DIR / f"{timestamp}_{safe_topic}.md"

    lines = [
        f"# Sessão de estudo: {plan.topic}",
        "",
        f"ID da sessão: {uuid.uuid4().hex[:8]}",
        f"Início: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"Duração planejada: {plan.duration_minutes} minutos" if plan.duration_minutes else "Duração planejada: não definida",
        "Status: em andamento",
        "",
        "## Objetivo",
        "",
        plan.objective,
        "",
    ]

    if plan.previous_notes_summary:
        lines.extend([
            "## Base das notas anteriores",
            "",
            plan.previous_notes_summary,
            "",
        ])

    lines.extend([
        "## Plano da sessão",
        "",
    ])

    for task in plan.tasks:
        if task.estimated_minutes:
            lines.append(f"- [ ] {task.title} ({task.estimated_minutes} min)")
        else:
            lines.append(f"- [ ] {task.title}")

    lines.extend([
        "",
        "## Pesquisas sugeridas",
        "",
    ])

    for query in plan.search_queries:
        lines.append(f"- {query}")

    lines.extend([
        "",
        "## Pesquisas realizadas",
        "",
        "## Anotações durante a sessão",
        "",
        "## Dúvidas",
        "",
        "## Resumo final",
        "",
        "## Próximos passos",
        "",
    ])

    for step in plan.next_steps:
        lines.append(f"- [ ] {step}")

    file_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return f"Arquivo de estudo criado em: {file_path}", file_path


def append_note(note_path: Path, text: str, section: str = "Anotações durante a sessão") -> str:
    if not note_path.exists():
        return f"Não encontrei a nota atual em: {note_path}"

    content = note_path.read_text(encoding="utf-8")
    line = f"- {datetime.now().strftime('%H:%M')}: {text}"

    updated = append_to_section(content, section, line)
    note_path.write_text(updated, encoding="utf-8")

    return f"Anotação adicionada em {section}."


def replace_section(note_path: Path, section: str, new_content: str) -> str:
    if not note_path.exists():
        return f"Não encontrei a nota atual em: {note_path}"

    content = note_path.read_text(encoding="utf-8")
    updated = replace_section_text(content, section, new_content)
    note_path.write_text(updated, encoding="utf-8")

    return f"Seção '{section}' atualizada."


def update_note_status(note_path: Path, status: str) -> str:
    if not note_path.exists():
        return f"Não encontrei a nota atual em: {note_path}"

    content = note_path.read_text(encoding="utf-8")
    updated = update_status_line(content, status)
    note_path.write_text(updated, encoding="utf-8")

    return f"Status atualizado para: {status}."