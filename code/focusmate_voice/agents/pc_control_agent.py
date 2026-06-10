from focusmate_voice.schemas.actions import AgentAction, ActionType
from focusmate_voice.tools.browser_tools import open_browser, search_web
from focusmate_voice.tools.app_tools import open_spotify, open_vscode
from focusmate_voice.tools.file_tools import create_study_note


def execute_action(action: AgentAction) -> str:
    params = action.parameters

    if action.action_type == ActionType.OPEN_BROWSER:
        return open_browser()

    if action.action_type == ActionType.SEARCH_WEB:
        return search_web(params["query"])

    if action.action_type == ActionType.OPEN_SPOTIFY:
        return open_spotify()

    if action.action_type == ActionType.OPEN_VSCODE:
        return open_vscode(params.get("path"))

    if action.action_type == ActionType.CREATE_STUDY_NOTE:
        return create_study_note(
            topic=params["topic"],
            tasks=params.get("tasks", []),
            duration_minutes=params.get("duration_minutes"),
        )

    if action.action_type == ActionType.PLAY_FOCUS_MUSIC:
        open_spotify()
        return search_web("Spotify playlist foco estudo")

    if action.action_type == ActionType.NO_ACTION:
        return "Nenhuma ação executada."

    return f"Ação ainda não implementada: {action.action_type}"