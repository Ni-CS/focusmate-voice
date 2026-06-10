from enum import Enum
from pydantic import BaseModel, Field
from typing import Any, Optional


class ActionType(str, Enum):
    OPEN_BROWSER = "open_browser"
    SEARCH_WEB = "search_web"
    OPEN_SPOTIFY = "open_spotify"
    PLAY_FOCUS_MUSIC = "play_focus_music"
    OPEN_VSCODE = "open_vscode"
    CREATE_STUDY_NOTE = "create_study_note"
    START_TIMER = "start_timer"
    SUMMARIZE_SESSION = "summarize_session"
    NO_ACTION = "no_action"


class AgentAction(BaseModel):
    action_type: ActionType
    description: str = Field(..., description="Natural language description of what will be done.")
    parameters: dict[str, Any] = Field(default_factory=dict)
    requires_confirmation: bool = False


class AgentPlan(BaseModel):
    user_intent: str
    topic: Optional[str] = None
    actions: list[AgentAction] = Field(default_factory=list)
    spoken_response: str