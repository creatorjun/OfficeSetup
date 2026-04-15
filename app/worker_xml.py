from __future__ import annotations
import subprocess
import time
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Slot
from app.models import ResultModel, ResultStatus
from app.core import save_office_xml


class XmlWorker(QObject):
    saved = Signal(object)
    install_done = Signal(object)
    error = Signal(str)
    log = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

    @Slot(list)
    def run(self, selected_apps: list[str]):
        xml_path: Path | None = None
        try:
            xml_path = save_office_xml(selected_apps)
            self.log.emit(f"option.xml 저장 완료: {xml_path}")

            result = ResultModel(command="setup.exe")
            self.saved.emit(result)

            setup_path = Path("office") / "setup.exe"
            if not setup_path.exists():
                self.log.emit("setup.exe 없음 — XML 저장만 완료")
                result.status = ResultStatus.SUCCESS
                self.install_done.emit(result)
                return

            self.log.emit("Office 설치 시작...")
            proc = subprocess.Popen(
                [str(setup_path), "/configure", str(xml_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=0x08000000,
            )

            elapsed = 0
            while proc.poll() is None:
                time.sleep(1)
                elapsed += 1
                self.log.emit(f"설치 진행 중... ({elapsed}초 경과)")

            stdout, stderr = proc.communicate()
            result.exit_code = proc.returncode
            result.status = ResultStatus.SUCCESS if proc.returncode == 0 else ResultStatus.FAILED
            result.stderr = stderr.decode("cp949", errors="replace")
            self.install_done.emit(result)

        except Exception as exc:
            self.error.emit(str(exc))

        finally:
            if xml_path is not None and xml_path.exists():
                try:
                    xml_path.unlink()
                    self.log.emit("option.xml 삭제 완료")
                except Exception as exc:
                    self.log.emit(f"option.xml 삭제 실패: {exc}")