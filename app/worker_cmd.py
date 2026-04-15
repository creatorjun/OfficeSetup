
from __future__ import annotations
import threading
from PySide6.QtCore import QObject, Signal, Slot
from app.models import CommandModel, ResultModel
from app.core import run_command


class CommandWorker(QObject):
    stdout_received = Signal(str)
    stderr_received = Signal(str)
    finished = Signal(object)
    error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._stop_event = threading.Event()

    @Slot(object)
    def run(self, model: CommandModel):
        self._stop_event.clear()
        try:
            result = run_command(
                model=model,
                stop_event=self._stop_event,
                on_stdout=lambda line: self.stdout_received.emit(line),
                on_stderr=lambda line: self.stderr_received.emit(line),
            )
            self.finished.emit(result)
        except Exception as exc:
            self.error.emit(str(exc))

    @Slot()
    def stop(self):
        self._stop_event.set()