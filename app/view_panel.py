from __future__ import annotations
from PySide6.QtCore import Signal, Slot, Qt
from PySide6.QtCore import QByteArray
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QWidget, QGridLayout, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame,
)

_APP_DATA = [
    ("파워포인트", "#D24726", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M13 10h-2V8h2c.55 0 1 .45 1 1s-.45 1-1 1zm9-7v18c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V3c0-1.1.9-2 2-2h16c1.1 0 2 .9 2 2zm-4 6c0-1.66-1.34-3-3-3H9v10h2v-4h3c1.66 0 3-1.34 3-3z"/></svg>"""),
    ("엑셀",       "#217346", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M14 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V8l-6-6zm-1 13.5l-2-3-2 3H7.5l2.75-4L7.5 8H9l2 3 2-3h1.5l-2.75 3.5 2.75 4H13zm1-8.5V3.5L18.5 8H14z"/></svg>"""),
    ("워드",       "#2B579A", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M14 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V8l-6-6zm-1 9H7v-2h6v2zm2 4H7v-2h8v2zm0-8V3.5L18.5 7H15z"/></svg>"""),
    ("아웃룩",     "#0072C6", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z"/></svg>"""),
    ("원드라이브", "#0078D4", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M19.35 10.04C18.67 6.59 15.64 4 12 4 9.11 4 6.6 5.64 5.35 8.04 2.34 8.36 0 10.91 0 14c0 3.31 2.69 6 6 6h13c2.76 0 5-2.24 5-5 0-2.64-2.05-4.78-4.65-4.96z"/></svg>"""),
    ("액세스",     "#A4373A", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M20 2H4c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-5 12H9v-2h6v2zm0-4H9V8h6v2z"/></svg>"""),
    ("링크",       "#0B53CE", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M17 12h-5v5h5v-5zM16 1v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2h-1V1h-2zm3 18H5V8h14v11z"/></svg>"""),
    ("퍼블리셔",   "#077568", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/></svg>"""),
]

_MAIN_QSS = """
QWidget#panelRoot {
    background: transparent;
}
QLabel#titleLabel {
    font-size: 15px;
    font-weight: 600;
    color: #1a1a2e;
    letter-spacing: 0.3px;
}
QLabel#subtitleLabel {
    font-size: 12px;
    color: #6b7280;
}
QPushButton#installBtn {
    background: #1d4ed8;
    border: none;
    border-radius: 8px;
    padding: 10px 32px;
    font-size: 13px;
    font-weight: 600;
    color: #ffffff;
    min-height: 40px;
}
QPushButton#installBtn:hover {
    background: #1e40af;
}
QPushButton#installBtn:pressed {
    background: #1e3a8a;
}
QPushButton#installBtn:disabled {
    background: #e5e7eb;
    color: #9ca3af;
}
"""

_CARD_NORMAL = """
    QFrame {{
        background: #ffffff;
        border: 1.5px solid #e5e7eb;
        border-radius: 12px;
    }}
    QFrame:hover {{
        border: 1.5px solid {color};
        background: #f8faff;
    }}
"""

_CARD_SELECTED = """
    QFrame {{
        background: #e8f0fe;
        border: 2px solid #0072C6;
        border-radius: 12px;
    }}
"""


class SelectableButton(QFrame):
    toggled = Signal(bool)

    def __init__(self, name: str, color: str, svg: str, parent=None):
        super().__init__(parent)
        self._selected = False
        self._color = color
        self._name = name
        self._svg_data = svg

        self.setFixedSize(120, 96)
        self.setCursor(Qt.PointingHandCursor)
        self._build_ui(svg, name)
        self._apply_style()

    def _build_ui(self, svg: str, name: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 14, 0, 10)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        self._svg_widget = QSvgWidget()
        self._svg_widget.setFixedSize(32, 32)
        self._svg_widget.load(QByteArray(svg.encode()))
        layout.addWidget(self._svg_widget, alignment=Qt.AlignCenter)

        self._label = QLabel(name)
        self._label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self._label)

    def _apply_style(self):
        if self._selected:
            self.setStyleSheet(_CARD_SELECTED.format())
            self._label.setStyleSheet(
                f"font-size: 12px; font-weight: 600; color: {self._color}; background: transparent; border: none;"
            )
            self._reload_svg(self._color)
        else:
            self.setStyleSheet(_CARD_NORMAL.format(color=self._color))
            self._label.setStyleSheet(
                "font-size: 12px; font-weight: 500; color: #374151; background: transparent; border: none;"
            )
            self._reload_svg("#9ca3af")

    def _reload_svg(self, color: str):
        svg = self._svg_data.replace('fill="white"', f'fill="{color}"')
        self._svg_widget.load(QByteArray(svg.encode()))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._selected = not self._selected
            self._apply_style()
            self.toggled.emit(self._selected)
        super().mousePressEvent(event)

    def is_selected(self) -> bool:
        return self._selected

    def name(self) -> str:
        return self._name


class CommandPanelView(QWidget):
    install_requested = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("panelRoot")
        self.setStyleSheet(_MAIN_QSS)
        self._buttons: list[SelectableButton] = []
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(20)

        header = QVBoxLayout()
        header.setSpacing(4)
        title = QLabel("Office 앱 선택")
        title.setObjectName("titleLabel")
        subtitle = QLabel("설치할 앱을 선택한 후 설치 버튼을 누르세요")
        subtitle.setObjectName("subtitleLabel")
        header.addWidget(title)
        header.addWidget(subtitle)
        root.addLayout(header)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: #f3f4f6; border: none;")
        root.addWidget(sep)

        grid = QGridLayout()
        grid.setSpacing(10)
        grid.setContentsMargins(0, 0, 0, 0)
        for i, (name, color, svg) in enumerate(_APP_DATA):
            btn = SelectableButton(name, color, svg)
            btn.toggled.connect(self._on_card_toggled)
            self._buttons.append(btn)
            grid.addWidget(btn, i // 4, i % 4)
        root.addLayout(grid)

        bottom = QHBoxLayout()
        bottom.setContentsMargins(0, 4, 0, 0)
        self._count_label = QLabel("0개 선택됨")
        self._count_label.setStyleSheet("font-size: 12px; color: #6b7280;")
        bottom.addWidget(self._count_label)
        bottom.addStretch()
        self._install_btn = QPushButton("설치 시작")
        self._install_btn.setObjectName("installBtn")
        self._install_btn.clicked.connect(self._on_install_clicked)
        bottom.addWidget(self._install_btn)
        root.addLayout(bottom)

    def _on_card_toggled(self, _: bool):
        count = sum(1 for b in self._buttons if b.is_selected())
        self._count_label.setText(f"{count}개 선택됨")

    @Slot()
    def _on_install_clicked(self):
        selected = [btn.name() for btn in self._buttons if btn.is_selected()]
        self.install_requested.emit(selected)