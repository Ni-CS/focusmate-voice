from focusmate_voice.schemas.study_plan import StudyPlan, StudyTask


def build_study_plan(
    topic: str,
    duration_minutes: int | None,
    previous_notes_summary: str | None = None,
) -> StudyPlan:
    effective_duration = duration_minutes or 30
    based_on_previous_notes = previous_notes_summary is not None

    objective = build_objective(topic, effective_duration, based_on_previous_notes)
    tasks = build_tasks(topic, effective_duration, based_on_previous_notes)
    search_queries = build_search_queries(topic, based_on_previous_notes)
    next_steps = build_next_steps(topic)

    return StudyPlan(
        topic=topic,
        duration_minutes=effective_duration,
        objective=objective,
        tasks=tasks,
        search_queries=search_queries,
        previous_notes_summary=previous_notes_summary,
        based_on_previous_notes=based_on_previous_notes,
        next_steps=next_steps,
    )


def build_objective(
    topic: str,
    duration_minutes: int,
    based_on_previous_notes: bool,
) -> str:
    if duration_minutes <= 5:
        return (
            f"Fazer uma revisão rápida de {topic}, registrando uma ideia principal "
            "e um próximo passo claro para continuar depois."
        )

    if based_on_previous_notes:
        return (
            f"Continuar o estudo de {topic}, retomando pontos úteis das sessões anteriores "
            f"e avançando de forma compatível com uma sessão de {duration_minutes} minutos."
        )

    return (
        f"Estudar {topic} em uma sessão inicial de {duration_minutes} minutos, "
        "priorizando conceitos básicos, exemplos e dúvidas principais."
    )


def build_tasks(
    topic: str,
    duration_minutes: int,
    based_on_previous_notes: bool,
) -> list[StudyTask]:
    if duration_minutes <= 3:
        return [
            StudyTask(f"Definir o foco imediato sobre {topic}", 1),
            StudyTask("Registrar uma ideia, dúvida ou próximo passo", max(1, duration_minutes - 1)),
        ]

    if duration_minutes <= 5:
        return [
            StudyTask("Revisar rapidamente o ponto mais recente das notas", 1 if based_on_previous_notes else None),
            StudyTask(f"Estudar um ponto específico de {topic}", 2),
            StudyTask("Registrar resumo curto e próximo passo", max(1, duration_minutes - 3)),
        ]

    if duration_minutes <= 15:
        return [
            StudyTask("Revisar notas anteriores", 3 if based_on_previous_notes else None),
            StudyTask(f"Estudar um conceito central de {topic}", 7),
            StudyTask("Registrar dúvidas e próximos passos", duration_minutes - 10 if duration_minutes > 10 else 5),
        ]

    if duration_minutes <= 30:
        return [
            StudyTask("Revisar notas anteriores", 5 if based_on_previous_notes else None),
            StudyTask(f"Estudar conceitos principais de {topic}", 10),
            StudyTask("Pesquisar exemplos práticos", 10),
            StudyTask("Escrever um resumo curto", 5),
        ]

    if duration_minutes <= 60:
        return [
            StudyTask("Revisar notas anteriores e pendências", 5 if based_on_previous_notes else None),
            StudyTask(f"Estudar conceitos centrais de {topic}", 15),
            StudyTask("Pesquisar exemplos e aplicações reais", 15),
            StudyTask("Relacionar o tema com o projeto ou disciplina", 10),
            StudyTask("Registrar resumo, dúvidas e próximos passos", duration_minutes - 45),
        ]

    return [
        StudyTask("Revisar notas anteriores e pendências", 10 if based_on_previous_notes else None),
        StudyTask(f"Estudar conceitos centrais de {topic}", 25),
        StudyTask("Pesquisar exemplos e aplicações reais", 20),
        StudyTask("Fazer uma pausa curta", 5),
        StudyTask("Aprofundar em um subtópico escolhido", 25),
        StudyTask("Registrar resumo, dúvidas e próximos passos", max(10, duration_minutes - 85)),
    ]


def build_search_queries(topic: str, based_on_previous_notes: bool) -> list[str]:
    queries = [
        f"{topic} introdução conceitos principais",
        f"{topic} exemplos aplicações reais",
        f"{topic} arquitetura funcionamento",
    ]

    if based_on_previous_notes:
        queries.append(f"{topic} tópicos avançados exemplos práticos")

    return queries


def build_next_steps(topic: str) -> list[str]:
    return [
        f"Revisar as dúvidas registradas sobre {topic}",
        f"Escolher um subtópico de {topic} para aprofundar",
        "Relacionar o conteúdo estudado com exemplos práticos",
    ]