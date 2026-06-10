from datetime import datetime

from focusmate_voice.schemas.study_session import StudySession
from focusmate_voice.tools.markdown_tools import (
    extract_section,
    get_checked_tasks,
    get_unchecked_tasks,
)


def build_session_summary_from_note(session: StudySession) -> str:
    if not session.note_path.exists():
        return build_fallback_summary(session)

    content = session.note_path.read_text(encoding="utf-8")

    annotations = extract_section(content, "Anotações durante a sessão")
    doubts = extract_section(content, "Dúvidas")
    checked_tasks = get_checked_tasks(content)
    unchecked_tasks = get_unchecked_tasks(content)

    real_duration_text = build_real_duration_text(session)

    lines = [
        f"Sessão sobre {session.topic} finalizada em {datetime.now().strftime('%d/%m/%Y %H:%M')}.",
        real_duration_text,
        "",
    ]

    if annotations:
        lines.extend([
            "Principais anotações registradas:",
            annotations,
            "",
        ])
    else:
        lines.extend([
            "Principais anotações registradas:",
            "- Nenhuma anotação foi registrada durante a sessão.",
            "",
        ])

    if doubts:
        lines.extend([
            "Dúvidas registradas:",
            doubts,
            "",
        ])

    if checked_tasks:
        lines.append("Tarefas marcadas como concluídas:")
        for task in checked_tasks:
            lines.append(f"- {clean_task_marker(task)}")
        lines.append("")

    if unchecked_tasks:
        lines.append("Tarefas que ficaram pendentes:")
        for task in unchecked_tasks:
            lines.append(f"- {clean_task_marker(task)}")
        lines.append("")

    lines.extend([
        "Próxima recomendação:",
        build_next_recommendation(session, annotations, doubts, unchecked_tasks),
    ])

    return "\n".join(lines).strip()


def build_real_duration_text(session: StudySession) -> str:
    elapsed = datetime.now() - session.started_at
    total_seconds = max(0, int(elapsed.total_seconds()))
    minutes = total_seconds // 60
    seconds = total_seconds % 60

    return f"Duração real aproximada: {minutes} min {seconds} s."


def clean_task_marker(task_line: str) -> str:
    return (
        task_line
        .replace("- [ ]", "")
        .replace("- [x]", "")
        .replace("- [X]", "")
        .strip()
    )


def build_next_recommendation(
    session: StudySession,
    annotations: str,
    doubts: str,
    unchecked_tasks: list[str],
) -> str:
    if doubts:
        return f"- Na próxima sessão, começar pelas dúvidas registradas sobre {session.topic}."

    if unchecked_tasks:
        first_pending = clean_task_marker(unchecked_tasks[0])
        return f"- Continuar pela tarefa pendente: {first_pending}"

    if annotations:
        return f"- Revisar as anotações desta sessão e escolher um subtópico de {session.topic} para aprofundar."

    return f"- Fazer uma nova sessão curta sobre {session.topic}, registrando pelo menos uma anotação ou dúvida."


def build_fallback_summary(session: StudySession) -> str:
    return (
        f"Sessão sobre {session.topic} finalizada em {datetime.now().strftime('%d/%m/%Y %H:%M')}.\n\n"
        "Não foi possível ler a nota da sessão para gerar um resumo detalhado."
    )