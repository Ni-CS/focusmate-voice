from dataclasses import dataclass, field


@dataclass
class StudyTask:
    title: str
    estimated_minutes: int | None = None


@dataclass
class StudyPlan:
    topic: str
    duration_minutes: int | None
    objective: str
    tasks: list[StudyTask] = field(default_factory=list)
    search_queries: list[str] = field(default_factory=list)
    previous_notes_summary: str | None = None
    based_on_previous_notes: bool = False
    next_steps: list[str] = field(default_factory=list)