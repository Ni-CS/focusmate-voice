import json
from pathlib import Path

from focusmate_voice.config.settings import STATE_DIR, ACTIVE_SESSION_FILE
from focusmate_voice.schemas.study_session import StudySession


_current_session: StudySession | None = None


def save_active_session(session: StudySession) -> None:
    global _current_session

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    _current_session = session

    ACTIVE_SESSION_FILE.write_text(
        json.dumps(session.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_active_session() -> StudySession | None:
    global _current_session

    if _current_session is not None:
        return _current_session

    if not ACTIVE_SESSION_FILE.exists():
        return None

    try:
        data = json.loads(ACTIVE_SESSION_FILE.read_text(encoding="utf-8"))
        _current_session = StudySession.from_dict(data)
        return _current_session
    except Exception:
        return None


def clear_active_session() -> None:
    global _current_session

    _current_session = None

    if ACTIVE_SESSION_FILE.exists():
        ACTIVE_SESSION_FILE.unlink()


def get_active_note_path() -> Path | None:
    session = load_active_session()
    return session.note_path if session else None