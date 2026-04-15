
from __future__ import annotations
from PySide6.QtCore import QThread, Signal, Slot, Property
from app.vm_base import BaseViewModel
from app.models import CommandModel, ResultModel
from app.worker_cmd import CommandWorker


class CommandViewModel(BaseViewModel):
    running_changed = Signal(bool)
    stdout_received = Signal(str)
    stderr_received = Signal(str)
    command_finished = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_running = False
        self._thread: QThread | None = None
        self._worker: CommandWorker | None = None

    def _get_is_running(self) -> bool:
        return self._is_running

    is_running = Property(bool, _get_is_running, notify=running_changed)

    def _set_running(self, value: bool):
        if self._is_running != value:
            self._is_running = value
            self.running_changed.emit(value)

    @Slot(str, str, float)
    def execute(self, command: str, working_dir: str = ".", timeout: float = 30.0):
        if self._is_running:
            return

        model = CommandModel(command=command, working_dir=working_dir, timeout=timeout)

        self._thread = QThread()
        self._worker = CommandWorker()
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(lambda: self._worker.run(model))
        self._worker.stdout_received.connect(self.stdout_received)
        self._worker.stderr_received.connect(self.stderr_received)
        self._worker.finished.connect(self._on_finished)
        self._worker.error.connect(self.error_occurred)

        self._set_running(True)
        self._thread.start()

    def _on_finished(self, result: ResultModel):
        self._set_running(False)
        self.command_finished.emit(result)
        if self._thread:
            self._thread.quit()
            self._thread.wait()

    @Slot()
    def abort(self):
        if self._worker:
            self._worker.stop()