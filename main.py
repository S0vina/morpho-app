import sys
from PyQt6.QtWidgets import QApplication
from src.ui.main_window import MainWindow
from src.controller.app_controller import AppController
from src.ui.themes import DARK_THEME


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_THEME)

    controller = AppController()
    window = MainWindow(controller)
    window.show()

    sys.exit(app.exec())