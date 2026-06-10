from focusmate_voice.agents.orchestrator_agent import run_focusmate_turn


FOCUSMATE_KEYWORDS = [
    "quero estudar",
    "estudar sobre",
    "estudar ",
    "sessão de estudo",
    "sessao de estudo",
    "inicie uma sessão",
    "inicia uma sessão",
    "iniciar sessão",
    "comece uma sessão",

    "pesquise",
    "pesquisar",
    "procure",
    "buscar",
    "busque",
    "abra uma busca",
    "abre uma busca",
    "abrir uma busca",
    "abra uma pesquisa",
    "abre uma pesquisa",
    "abrir uma pesquisa",
    "abra o navegador",
    "abre o navegador",
    "abrir o navegador",
    "abra o google",
    "abre o google",
    "abrir o google",

    "anote",
    "registre",

    "quanto tempo falta",
    "tempo restante",

    "finalize a sessão",
    "finalizar sessão",
    "encerre a sessão",
    "encerrar sessão",

    "spotify",
    "playlist",
    "música",
    "musica",
    "toque",
    "tocar",
    "coloque",
    "bote",
]


def should_handle_with_focusmate(user_text: str) -> bool:
    lowered = user_text.lower().strip()

    if any(keyword in lowered for keyword in FOCUSMATE_KEYWORDS):
        return True

    # Fallback para comandos imperativos de navegador/pesquisa.
    if any(word in lowered for word in ["navegador", "google", "busca", "pesquisa"]):
        if any(word in lowered for word in ["abra", "abre", "abrir", "pesquise", "pesquisar", "buscar", "busque", "procure"]):
            return True

    return False


def handle_focusmate_or_none(user_text: str) -> str | None:
    if not should_handle_with_focusmate(user_text):
        return None

    return run_focusmate_turn(user_text)