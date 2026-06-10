import re
import uuid
from datetime import datetime

from focusmate_voice.agents.notes_memory_agent import build_previous_notes_context
from focusmate_voice.agents.study_planner_agent import build_study_plan
from focusmate_voice.schemas.study_session import StudySession
from focusmate_voice.tools.browser_tools import open_searches, search_web
from focusmate_voice.tools.file_tools import create_study_note_from_plan, append_note, replace_section
from focusmate_voice.tools.spotify_tools import open_spotify_playlist
from focusmate_voice.tools.timer_tools import study_timer
from focusmate_voice.tools.vscode_tools import open_vscode
from focusmate_voice.agents.session_summary_agent import build_session_summary_from_note
from focusmate_voice.tools.file_tools import update_note_status
from focusmate_voice.state.session_state import (
    save_active_session,
    load_active_session,
    clear_active_session,
    get_active_note_path,
)


def run_focusmate_turn(user_text: str) -> str:
    text = user_text.strip()
    lowered = text.lower()

    if is_search_command(lowered):
        return handle_search_command(text)

    if is_start_study_command(lowered):
        return start_study_session(text)

    if is_music_command(lowered):
        return handle_music_command(text)

    if is_note_command(lowered):
        return add_voice_note(text)

    if is_remaining_time_command(lowered):
        return study_timer.remaining_text()

    if is_finish_session_command(lowered):
        return finish_study_session()

    return "Não identifiquei um comando de estudo. Posso iniciar uma sessão, pesquisar algo, abrir música, anotar, informar o tempo restante ou finalizar a sessão."

def is_start_study_command(lowered: str) -> bool:
    keywords = [
        "quero estudar",
        "iniciar sessão",
        "inicie uma sessão",
        "começar uma sessão",
        "comece uma sessão",
        "sessão de estudo",
        "sessao de estudo",
        "estudar sobre",
    ]
    return any(k in lowered for k in keywords)

def is_search_command(lowered: str) -> bool:
    lowered = lowered.strip()

    direct_keywords = [
        "pesquise",
        "pesquisar",
        "procure",
        "buscar",
        "busque",
    ]

    if any(lowered.startswith(keyword) for keyword in direct_keywords):
        return True

    # Casos como:
    # "abra o navegador e pesquise X"
    # "abre uma busca no navegador sobre X"
    # "abrir o google e pesquisar X"
    browser_words = ["navegador", "google", "aba", "busca", "pesquisa"]
    search_words = ["pesquis", "busc", "procure", "procurar"]

    has_browser_context = any(word in lowered for word in browser_words)
    has_search_intent = any(word in lowered for word in search_words)

    if has_browser_context and has_search_intent:
        return True

    browser_action_patterns = [
        r"\b(abre|abra|abrir)\b.*\b(navegador|google|busca|pesquisa|aba)\b",
        r"\b(navegador|google|busca|pesquisa|aba)\b.*\b(pesquise|pesquisar|buscar|busque|procure)\b",
    ]

    return any(re.search(pattern, lowered) for pattern in browser_action_patterns)


def extract_search_query(user_text: str, active_topic: str | None = None) -> str:
    text = user_text.strip().strip(".?!,;:")

    # Remove frases imperativas comuns mantendo apenas o conteúdo da busca.
    patterns = [
        r"^(por favor,?\s*)?(abra|abre|abrir)\s+o\s+navegador\s+e\s+(pesquise|pesquisar|procure|buscar|busque)\s+",
        r"^(por favor,?\s*)?(abra|abre|abrir)\s+uma\s+(aba|busca|pesquisa)\s+(no\s+navegador\s+)?(e\s+)?(pesquise|pesquisar|procure|buscar|busque)?\s*",
        r"^(por favor,?\s*)?(abra|abre|abrir)\s+o\s+google\s+e\s+(pesquise|pesquisar|procure|buscar|busque)\s+",
        r"^(por favor,?\s*)?(no\s+navegador\s+)?(pesquise|pesquisar|procure|buscar|busque)\s+sobre\s+",
        r"^(por favor,?\s*)?(no\s+navegador\s+)?(pesquise|pesquisar|procure|buscar|busque)\s+",
        r"^(por favor,?\s*)?(faça|faca)\s+uma\s+(busca|pesquisa)\s+sobre\s+",
        r"^(por favor,?\s*)?(faça|faca)\s+uma\s+(busca|pesquisa)\s+",
    ]

    for pattern in patterns:
        new_text = re.sub(pattern, "", text, flags=re.IGNORECASE).strip()
        if new_text != text:
            text = new_text
            break

    text = text.strip().strip(".?!,;:")

    if not text and active_topic:
        return f"{active_topic} conceitos exemplos"

    # Só adiciona o tema da sessão quando a busca for claramente genérica.
    # Exemplo: "pesquise exemplos práticos" -> "exemplos práticos <tema>"
    # Mas não altera perguntas independentes como "qual é a capital dos Estados Unidos".
    if active_topic and should_append_active_topic(text):
        text = f"{text} {active_topic}"

    return text or "conceitos exemplos"


def should_append_active_topic(query: str) -> bool:
    lowered = query.lower()

    independent_question_markers = [
        "qual é",
        "qual e",
        "quem é",
        "quem e",
        "onde fica",
        "quando",
        "por que",
        "porque",
        "como funciona",
        "capital",
        "estados unidos",
        "brasil",
    ]

    if any(marker in lowered for marker in independent_question_markers):
        return False

    generic_terms = [
        "exemplos",
        "aplicações",
        "aplicacoes",
        "conceitos",
        "arquitetura",
        "funcionamento",
        "comunicação",
        "comunicacao",
        "resumo",
        "introdução",
        "introducao",
    ]

    return any(term in lowered for term in generic_terms)


def handle_search_command(user_text: str) -> str:
    session = load_active_session()

    active_topic = session.topic if session else None
    query = extract_search_query(user_text, active_topic=active_topic)

    search_web(query)

    if session:
        append_note(
            session.note_path,
            f"Busca no navegador: {query}",
            section="Pesquisas realizadas",
        )
        return f"Abri uma pesquisa no navegador sobre: {query}. Registrei a busca na nota da sessão."

    return f"Abri uma pesquisa no navegador sobre: {query}."

def is_note_command(lowered: str) -> bool:
    return lowered.startswith("anote") or lowered.startswith("adicione uma anotação") or lowered.startswith("registre")


def is_remaining_time_command(lowered: str) -> bool:
    keywords = [
        "quanto tempo falta",
        "tempo restante",
        "quanto falta",
    ]
    return any(k in lowered for k in keywords)


def is_finish_session_command(lowered: str) -> bool:
    keywords = [
        "finalize a sessão",
        "finalizar sessão",
        "encerre a sessão",
        "encerrar sessão",
        "termine a sessão",
    ]
    return any(k in lowered for k in keywords)


def parse_duration_minutes(user_text: str) -> int | None:
    lowered = user_text.lower()

    patterns = [
        r"\bpor\s+(\d+)\s+minutos?\b",
        r"\bpor\s+(\d+)\s+min\b",
        r"\bdurante\s+(\d+)\s+minutos?\b",
        r"\bdurante\s+(\d+)\s+min\b",
        r"\b(\d+)\s+minutos?\b",
        r"\b(\d+)\s+min\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, lowered)
        if match:
            return int(match.group(1))

    number_words = {
        "dez": 10,
        "quinze": 15,
        "vinte": 20,
        "vinte e cinco": 25,
        "trinta": 30,
        "quarenta": 40,
        "quarenta e cinco": 45,
        "cinquenta": 50,
        "sessenta": 60,
        "uma hora": 60,
    }

    for word, value in number_words.items():
        if word in lowered and ("minuto" in lowered or "hora" in lowered):
            return value

    return None


def clean_text_for_topic(user_text: str) -> str:
    text = user_text

    duration_patterns = [
        r"\bpor\s+\d+\s+minutos?\b",
        r"\bpor\s+\d+\s+min\b",
        r"\bdurante\s+\d+\s+minutos?\b",
        r"\bdurante\s+\d+\s+min\b",
        r"\b\d+\s+minutos?\b",
        r"\b\d+\s+min\b",
        r"\bpor\s+uma\s+hora\b",
    ]

    for pattern in duration_patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    cleanup_patterns = [
        r"\bcom\s+spotify\b.*$",
        r"\bno\s+spotify\b.*$",
        r"\bcom\s+música\b.*$",
        r"\bcom\s+musica\b.*$",
        r"\bcom\s+playlist\b.*$",
        r"\bna\s+playlist\b.*$",
        r"\bplaylist\b.*$",
        r"\bspotify\b.*$",
    ]

    for pattern in cleanup_patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE).strip()

    return text.strip()


def extract_topic(user_text: str) -> str:
    cleaned = clean_text_for_topic(user_text)
    lowered = cleaned.lower()

    markers = [
        "sessão de estudo sobre ",
        "sessao de estudo sobre ",
        "quero estudar sobre ",
        "quero estudar ",
        "estudar sobre ",
        "estudar ",
        "sobre ",
    ]

    for marker in markers:
        if marker in lowered:
            start = lowered.index(marker) + len(marker)
            topic = cleaned[start:].strip().strip(".?!,;:")
            return normalize_topic_alias(topic)

    return "sistemas multi-agentes"


def normalize_topic_alias(topic: str) -> str:
    topic = topic.strip().strip(".?!,;:")

    # Remove artigos comuns no começo sem assumir o assunto.
    topic = re.sub(r"^(o|a|os|as|um|uma)\s+", "", topic, flags=re.IGNORECASE).strip()

    # Normalização genérica de espaços.
    topic = re.sub(r"\s+", " ", topic).strip()

    return topic or "tema não especificado"

def wants_web_search(user_text: str) -> bool:
    lowered = user_text.lower()

    keywords = [
        "pesquise",
        "pesquisar",
        "procure",
        "buscar",
        "busque",
        "abra uma pesquisa",
        "abrir uma pesquisa",
        "abre uma pesquisa",
        "abra uma busca",
        "abrir uma busca",
        "busca no navegador",
        "pesquisa no navegador",
        "pesquisar no navegador",
    ]

    return any(keyword in lowered for keyword in keywords)

def wants_music(user_text: str) -> bool:
    lowered = user_text.lower()
    return any(word in lowered for word in ["música", "musica", "spotify", "playlist"])


def start_study_session(user_text: str) -> str:
    topic = extract_topic(user_text)
    duration_minutes = parse_duration_minutes(user_text)
    music = wants_music(user_text)
    music_query = extract_music_query(user_text) if music else None

    previous_context = build_previous_notes_context(topic)
    previous_summary = previous_context.useful_summary

    plan = build_study_plan(
        topic=topic,
        duration_minutes=duration_minutes,
        previous_notes_summary=previous_summary,
    )

    file_message, note_path = create_study_note_from_plan(plan)

    should_open_searches = wants_web_search(user_text)

    search_results = []
    if should_open_searches:
        search_results = open_searches(plan.search_queries, max_searches=2)

    spotify_message = None
    if music and music_query:
        spotify_message = open_spotify_playlist(music_query)

    # Abrir o VS Code depois das automações GUI evita que o PyAutoGUI digite na nota.
    vscode_message = open_vscode(note_path)

    timer_message = None
    timer_running = False

    if duration_minutes:
        timer_message = study_timer.start(
            duration_minutes,
            on_finish=lambda msg: print(f"\n[FOCUSMATE TIMER] {msg}")
        )
        timer_running = True

    session = StudySession(
        session_id=uuid.uuid4().hex[:8],
        topic=topic,
        note_path=note_path,
        started_at=datetime.now(),
        duration_minutes=duration_minutes,
        tasks=[task.title for task in plan.tasks],
        search_queries=plan.search_queries,
        timer_running=timer_running,
    )

    save_active_session(session)

    parts = [
        f"Sessão criada sobre {topic}.",
    ]

    if previous_context.has_useful_content:
        parts.append("Usei conteúdo das notas anteriores para montar uma progressão.")
    elif previous_context.found_paths:
        parts.append("Encontrei notas anteriores, mas sem conteúdo suficiente para progressão. Criei um plano direto para esta sessão.")
    else:
        parts.append("Não encontrei notas anteriores desse tema, então criei um plano inicial.")

    if duration_minutes:
        parts.append(f"O plano foi ajustado para {duration_minutes} minutos.")

    parts.append("Criei a nota da sessão e abri no VS Code.")

    if search_results:
        parts.append(f"Abri {len(search_results)} pesquisas no navegador.")

    if spotify_message and music_query:
        parts.append(f"Também abri o Spotify com uma playlist de {music_query}.")

    if timer_message:
        parts.append(timer_message)

    return " ".join(parts)

def is_music_command(lowered: str) -> bool:
    keywords = [
        "spotify",
        "música",
        "musica",
        "playlist",
        "toque",
        "tocar",
        "coloque",
        "bote",
        "abra uma música",
        "abra uma musica",
        "abre uma música",
        "abre uma musica",
    ]
    return any(keyword in lowered for keyword in keywords)


def extract_music_query(user_text: str) -> str:
    text = user_text.strip()
    lowered = text.lower()

    patterns = [
        r".*\bplaylist\s+de\s+(.+)$",
        r".*\bplaylist\s+(.+)$",
        r".*\bmúsica\s+de\s+(.+)$",
        r".*\bmusica\s+de\s+(.+)$",
        r".*\bmúsica\s+(.+)$",
        r".*\bmusica\s+(.+)$",
        r".*\bspotify\s+na\s+playlist\s+de\s+(.+)$",
        r".*\bspotify\s+com\s+playlist\s+de\s+(.+)$",
        r".*\bspotify\s+(.+)$",
        r".*\btoque\s+(.+)$",
        r".*\btocar\s+(.+)$",
        r".*\bcoloque\s+(.+)$",
        r".*\bbote\s+(.+)$",
    ]

    for pattern in patterns:
        match = re.match(pattern, lowered, flags=re.IGNORECASE)
        if match:
            query = match.group(1).strip().strip(".?!,;:")
            return cleanup_music_query(query)

    if "foco" in lowered:
        return "foco estudo"

    return "foco estudo"


def cleanup_music_query(query: str) -> str:
    cleanup_prefixes = [
        "uma playlist de ",
        "uma playlist ",
        "playlist de ",
        "playlist ",
        "música de ",
        "musica de ",
        "música ",
        "musica ",
    ]

    query = query.strip().strip(".?!,;:")

    lowered = query.lower()
    for prefix in cleanup_prefixes:
        if lowered.startswith(prefix):
            query = query[len(prefix):].strip()
            break

    return query or "foco estudo"


def handle_music_command(user_text: str) -> str:
    music_query = extract_music_query(user_text)

    open_spotify_playlist(music_query)

    return f"Abri o Spotify e pesquisei uma playlist de {music_query}."

def add_voice_note(user_text: str) -> str:
    note_path = get_active_note_path()

    if not note_path:
        return "Não há sessão ativa para registrar a anotação."

    text = user_text.strip()

    prefixes = [
        "anote que",
        "anote",
        "adicione uma anotação",
        "registre que",
        "registre",
    ]

    lowered = text.lower()

    for prefix in prefixes:
        if lowered.startswith(prefix):
            text = text[len(prefix):].strip()
            break

    if not text:
        return "Não identifiquei o conteúdo da anotação."

    return append_note(note_path, text, section="Anotações durante a sessão")


def finish_study_session() -> str:
    session = load_active_session()

    if not session:
        return "Não há sessão ativa para finalizar."

    timer_status = study_timer.stop()

    summary = build_session_summary_from_note(session)

    replace_section(session.note_path, "Resumo final", summary)
    update_note_status(session.note_path, "finalizada")

    session.status = "finished"
    save_active_session(session)
    clear_active_session()

    return f"Sessão finalizada. {timer_status} Resumo final salvo na nota."


def build_final_summary(session: StudySession) -> str:
    lines = [
        f"Sessão sobre {session.topic} finalizada em {datetime.now().strftime('%d/%m/%Y %H:%M')}.",
        "",
        "Pontos trabalhados:",
    ]

    for task in session.tasks:
        lines.append(f"- {task}")

    lines.extend([
        "",
        "Próxima recomendação:",
        f"- Revisar a nota desta sessão e continuar a partir dos próximos passos registrados sobre {session.topic}.",
    ])

    return "\n".join(lines)