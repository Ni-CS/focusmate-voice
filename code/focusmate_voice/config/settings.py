from pathlib import Path


APP_NAME = "FocusMate Voice"

FOCUSMATE_HOME = Path.home() / "FocusMateVoice"
SESSIONS_DIR = FOCUSMATE_HOME / "sessions"
STATE_DIR = FOCUSMATE_HOME / "state"

ACTIVE_SESSION_FILE = STATE_DIR / "active_session.json"

DEFAULT_MAX_PREVIOUS_NOTES = 3
DEFAULT_MAX_BROWSER_SEARCHES = 3