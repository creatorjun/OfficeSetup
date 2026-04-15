from __future__ import annotations
from pathlib import Path
from PySide6.QtCore import Slot, Qt, QByteArray, QBuffer, QIODevice
from PySide6.QtGui import QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QStatusBar,
)
from app.vm_result import ResultViewModel
from app.view_panel import CommandPanelView

_ICON_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <rect x="2"  y="2"  width="45" height="45" rx="3" fill="#E8472A"/>
  <rect x="53" y="2"  width="45" height="45" rx="3" fill="#3DAA6A"/>
  <rect x="2"  y="53" width="45" height="45" rx="3" fill="#5BADD6"/>
  <rect x="53" y="53" width="45" height="45" rx="3" fill="#F5BE2A"/>
</svg>"""


def _make_icon() -> QIcon:
    renderer = QSvgRenderer(QByteArray(_ICON_SVG))
    pixmap = QPixmap(256, 256)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


class _TitleBar(QWidget):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(56)
        self.setStyleSheet("""
            QWidget {
                background: transparent;
                border-bottom: 1px solid #f0f0f0;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)

        icon_dot = QLabel("⬡")
        icon_dot.setStyleSheet(
            "font-size: 18px; color: #1d4ed8; background: transparent; border: none;"
        )
        layout.addWidget(icon_dot)

        lbl = QLabel(title)
        lbl.setStyleSheet("""
            font-size: 15px;
            font-weight: 700;
            color: #111827;
            letter-spacing: 0.2px;
            background: transparent;
            border: none;
        """)
        layout.addWidget(lbl)
        layout.addStretch()

        ver_lbl = QLabel("v1.0")
        ver_lbl.setStyleSheet(
            "font-size: 11px; color: #9ca3af; background: transparent; border: none;"
        )
        layout.addWidget(ver_lbl)


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Office Installer")
        self.setMinimumSize(620, 420)
        self.setStyleSheet("QMainWindow { background: #f9fafb; }")
        self.setWindowIcon(_make_icon())

        self._vm = ResultViewModel(self)

        central = QWidget()
        central.setStyleSheet("background: #f9fafb;")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(_TitleBar("Office 설치 관리자"))

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 24, 24, 24)
        self._panel = CommandPanelView()
        body_layout.addWidget(self._panel)
        body_layout.addStretch()
        root.addWidget(body, stretch=1)

        self._status_bar = QStatusBar()
        self._status_bar.setFixedHeight(30)
        self._status_bar.setStyleSheet("""
            QStatusBar {
                background: #ffffff;
                border-top: 1px solid #f0f0f0;
                font-size: 12px;
                color: #6b7280;
                padding-left: 12px;
            }
        """)
        self._status_bar.showMessage("준비")
        self.setStatusBar(self._status_bar)
        self._wire_signals()

    def _wire_signals(self):
        self._panel.install_requested.connect(self._vm.start_install)
        self._vm.busy_changed.connect(self._on_busy_changed)
        self._vm.log_received.connect(self._status_bar.showMessage)
        self._vm.install_done.connect(self._on_install_done)
        self._vm.install_error.connect(self._on_install_error)

    @Slot(bool)
    def _on_busy_changed(self, busy: bool):
        self._panel.setEnabled(not busy)
        self._status_bar.showMessage("설치 진행 중..." if busy else "준비")

    @Slot(object)
    def _on_install_done(self, result):
        from app.models import ResultStatus
        msg = "✓ 설치가 완료되었습니다" if result.status == ResultStatus.SUCCESS else f"✗ 설치 실패 (exit={result.exit_code})"
        self._status_bar.showMessage(msg)

    @Slot(str)
    def _on_install_error(self, msg: str):
        self._status_bar.showMessage(f"오류: {msg}")