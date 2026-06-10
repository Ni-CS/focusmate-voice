import threading
import time
from datetime import datetime, timedelta
from typing import Callable


class StudyTimer:
    def __init__(self) -> None:
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._end_time: datetime | None = None
        self._duration_minutes: int | None = None
        self._running = False
        self._on_finish: Callable[[str], None] | None = None

    def start(self, minutes: int, on_finish: Callable[[str], None] | None = None) -> str:
        self.stop()

        self._duration_minutes = minutes
        self._end_time = datetime.now() + timedelta(minutes=minutes)
        self._stop_event.clear()
        self._running = True
        self._on_finish = on_finish

        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

        return f"Timer iniciado por {minutes} minutos."

    def _run(self) -> None:
        while not self._stop_event.is_set():
            if self._end_time and datetime.now() >= self._end_time:
                self._running = False
                message = "Tempo de estudo finalizado. Você pode encerrar a sessão ou adicionar mais alguns minutos."

                if self._on_finish:
                    self._on_finish(message)
                else:
                    print(f"\n[TIMER] {message}")

                return

            time.sleep(1)

    def stop(self) -> str:
        if self._thread and self._thread.is_alive():
            self._stop_event.set()

        self._running = False
        self._thread = None
        self._end_time = None

        return "Timer parado."

    def remaining_text(self) -> str:
        if not self._running or not self._end_time:
            return "Nenhum timer ativo."

        remaining = self._end_time - datetime.now()
        total_seconds = max(0, int(remaining.total_seconds()))
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        return f"Faltam {minutes} minutos e {seconds} segundos."

    @property
    def running(self) -> bool:
        return self._running


study_timer = StudyTimer()