from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class StudySession:
    session_id: str
    topic: str
    note_path: Path
    started_at: datetime
    duration_minutes: int | None = None
    status: str = "active"
    tasks: list[str] = field(default_factory=list)
    search_queries: list[str] = field(default_factory=list)
    timer_running: bool = False

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["note_path"] = str(self.note_path)
        data["started_at"] = self.started_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StudySession":
        return cls(
            session_id=data["session_id"],
            topic=data["topic"],
            note_path=Path(data["note_path"]),
            started_at=datetime.fromisoformat(data["started_at"]),
            duration_minutes=data.get("duration_minutes"),
            status=data.get("status", "active"),
            tasks=data.get("tasks", []),
            search_queries=data.get("search_queries", []),
            timer_running=data.get("timer_running", False),
        )