import sys
from PySide6.QtWidgets import QApplication
from app.view_main import MainWindow, _make_icon


def main():
    app = QApplication(sys.argv)
    app.setWindowIcon(_make_icon())
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()