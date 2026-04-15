
from __future__ import annotations
from PySide6.QtCore import QThread, Signal, Slot, Property
from app.vm_base import BaseViewModel
from app.models import ResultModel
from app.worker_xml import XmlWorker


class ResultViewModel(BaseViewModel):
    busy_changed = Signal(bool)
    log_received = Signal(str)
    xml_saved = Signal(object)
    install_done = Signal(object)
    install_error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_busy = False
        self._thread: QThread | None = None
        self._worker: XmlWorker | None = None

    def _get_is_busy(self) -> bool:
        return self._is_busy

    is_busy = Property(bool, _get_is_busy, notify=busy_changed)

    def _set_busy(self, value: bool):
        if self._is_busy != value:
            self._is_busy = value
            self.busy_changed.emit(value)

    @Slot(list)
    def start_install(self, selected_apps: list[str]):
        if self._is_busy:
            return

        self._thread = QThread()
        self._worker = XmlWorker()
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(lambda: self._worker.run(selected_apps))
        self._worker.log.connect(self.log_received)
        self._worker.saved.connect(self.xml_saved)
        self._worker.install_done.connect(self._on_install_done)
        self._worker.error.connect(self._on_error)

        self._set_busy(True)
        self._thread.start()

    def _on_install_done(self, result: ResultModel):
        self._set_busy(False)
        self.install_done.emit(result)
        if self._thread:
            self._thread.quit()
            self._thread.wait()

    def _on_error(self, msg: str):
        self._set_busy(False)
        self.install_error.emit(msg)
        self.error_occurred.emit(msg)
        if self._thread:
            self._thread.quit()
            self._thread.wait()