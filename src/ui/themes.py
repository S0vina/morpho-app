DARK_THEME = """
    QMainWindow, QWidget {
        background-color: #1e1e2e;
        color: #cdd6f4;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 13px;
    }

    QLabel {
        color: #cdd6f4;
    }

    QPushButton {
        background-color: #313244;
        color: #cdd6f4;
        border: 1px solid #45475a;
        border-radius: 6px;
        padding: 6px 14px;
    }

    QPushButton:hover {
        background-color: #45475a;
        border-color: #89b4fa;
    }

    QPushButton:pressed {
        background-color: #89b4fa;
        color: #1e1e2e;
    }

    QPushButton:disabled {
        background-color: #1e1e2e;
        color: #585b70;
        border-color: #313244;
    }

    QSlider::groove:horizontal {
        background-color: #313244;
        height: 4px;
        border-radius: 2px;
    }

    QSlider::handle:horizontal {
        background-color: #89b4fa;
        width: 14px;
        height: 14px;
        margin: -5px 0;
        border-radius: 7px;
    }

    QSlider::sub-page:horizontal {
        background-color: #89b4fa;
        border-radius: 2px;
    }

    QComboBox {
        background-color: #313244;
        color: #cdd6f4;
        border: 1px solid #45475a;
        border-radius: 6px;
        padding: 4px 10px;
    }

    QComboBox:hover {
        border-color: #89b4fa;
    }

    QComboBox QAbstractItemView {
        background-color: #313244;
        color: #cdd6f4;
        selection-background-color: #89b4fa;
        selection-color: #1e1e2e;
    }

    QStatusBar {
        background-color: #181825;
        color: #6c7086;
        font-size: 11px;
    }

    QSplitter::handle {
        background-color: #45475a;
        width: 2px;
    }

    QMessageBox {
        background-color: #1e1e2e;
        color: #cdd6f4;
    }
"""
