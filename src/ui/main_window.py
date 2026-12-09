from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QSplitter,
    QStatusBar,
    QMessageBox,
)
from PyQt6.QtCore import Qt

from src.controller.app_controller import AppController
from src.ui.painels.overview import OverviewPanel
from src.ui.painels.zoom import ZoomPanel
from src.ui.controls.toolbar import Toolbar


class MainWindow(QMainWindow):
    """
    Root window. Owns the layout and wires controller signals to UI slots.
    Does not contain any logic — only layout and connections.
    """

    def __init__(self, controller: AppController):
        super.__init__()
        self.controller = controller

        self._setup_window()
        self._setup_panels()
        self._setup_layout()
        self._setup_statusbar()
        self._connect_signals()

        # Initial state — controls disabled until image + algorithm loaded
        self.toolbar.set_controls_enabled(False)

    def _setup_window(self) -> None:
        self.setWindowTitle("Morpho — Morphological Operations Visualizer")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 800)

    def _setup_panels(self) -> None:
        self.overview = OverviewPanel()
        self.zoom = ZoomPanel()
        self.toolbar = Toolbar(self.controller)

    def _setup_layout(self) -> None:
        # Panels side by side
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.overview)
        splitter.addWidget(self.zoom)
        splitter.setSizes([600, 480])
        splitter.setHandleWidth(2)

        # Panels on top, toolbar on bottom
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        layout.addWidget(splitter, stretch=1)
        layout.addWidget(self.toolbar)

        self.setCentralWidget(central)

    def _setup_statusbar(self) -> None:
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Load an image to get started.")

    def _connect_signals(self) -> None:
        self.controller.ready.connect(self._on_ready)
        self.controller.step_changed.connect(self._on_step_changed)
        self.controller.part_changed.connect(self._on_part_changed)
        self.controller.playback_state.connect(self._on_playback_state)
        self.controller.error.connect(self._on_error)

    def _on_ready(self) -> None:
        self.toolbar.set_controls_enabled(True)
        self.toolbar.reset_scrubber(self.controller.player.total_steps)
        step = self.controller.current_step
        if step:
            self.overview.update_step(step)
            self.zoom.update_step(step)
        self.status.showMessage("Ready. Press play or step through manually.")

    def _on_step_changed(self, step) -> None:
        self.overview.update_step(step)
        self.zoom.update_step(step)
        self.toolbar.update_scrubber(self.controller.player.step_index)
        self.status.showMessage(
            f"Part {self.controller.player.part_index + 1} · "
            f"Step {self.controller.player.step_index + 1} / "
            f"{self.controller.player.total_steps} · "
            f"{step.label}"
        )

    def _on_part_changed(self, part_index: int) -> None:
        self.status.showMessage(f"Switched to SE pass {part_index + 1}.")

    def _on_playback_state(self, playing: bool) -> None:
        self.toolbar.set_playing(playing)

    def _on_error(self, message: str) -> None:
        QMessageBox.critical(self, "Error", message)
        self.status.showMessage(f"Error: {message}")
