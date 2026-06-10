from focusmate_voice.schemas.actions import AgentAction, ActionType


SAFE_ACTIONS = {
    ActionType.OPEN_BROWSER,
    ActionType.SEARCH_WEB,
    ActionType.OPEN_SPOTIFY,
    ActionType.PLAY_FOCUS_MUSIC,
    ActionType.OPEN_VSCODE,
    ActionType.CREATE_STUDY_NOTE,
    ActionType.START_TIMER,
    ActionType.SUMMARIZE_SESSION,
    ActionType.NO_ACTION,
}


ALWAYS_CONFIRM = set()


BLOCKED_KEYWORDS = [
    "delete",
    "remove",
    "rm -rf",
    "format",
    "shutdown",
    "reboot",
    "purchase",
    "buy",
    "send email",
    "send message",
    "password",
]


def validate_action(action: AgentAction) -> tuple[bool, str]:
    if action.action_type not in SAFE_ACTIONS:
        return False, f"Ação não permitida: {action.action_type}"

    text = f"{action.description} {action.parameters}".lower()

    for keyword in BLOCKED_KEYWORDS:
        if keyword in text:
            return False, f"Ação bloqueada por segurança: contém '{keyword}'"

    if action.action_type in ALWAYS_CONFIRM:
        return False, "Ação exige confirmação explícita."

    return True, "Ação aprovada."