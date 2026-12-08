from PyQt6.QtCore import QObject, QTimer, pyqtSignal
from PyQt6.QtWidgets import QFileDialog

from pdi import MorphStep
from animator.recorder import Recorder
from animator.player import Player


class AppController(QObject):
    # --- Signals (controller → UI) ---
    ready = pyqtSignal()  # recording done, player loaded
    step_changed = pyqtSignal(MorphStep)  # UI panels should update
    part_changed = pyqtSignal(int)  # SE pass switched
    playback_state = pyqtSignal(bool)  # True = playing, False = paused
    error = pyqtSignal(str)  # something went wrong, show message

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self._image_path: str | None = None
        self._image = None  # loaded image (pdi_lib Image)
        self._player: Player | None = None

        # Timer drives auto-advance during play()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    # === Privados ===
    def _build_player(self, player):
        self._player = player
        self.ready.emit()

    # === Carregando as imagens ===
    def load_image(self, path: str) -> None:
        """Load image from path. Called by UI after file dialog."""
        try:
            from pdi import Image

            self._image_path = path
            self._image = Image.get_data(path)
        except Exception as e:
            self.error.emit(f"Failed to load image: {e}")

    def request_image_dialog(self, parent=None) -> None:
        """
        Open a file dialog and load the selected image.
        Controller owns the dialog so the UI stays decoupled.
        """
        path, _ = QFileDialog.getOpenFileName(
            parent, "Select Image", "", "Images (*.png *.jpg *.bmp *.tif)"
        )
        if path:
            self.load_image(path)

    # === Gravando execucao ===
    def run_algorithm(self, algorithm_fn, se) -> None:
        """
        Receive an algorithm step generator and record it.

        Usage:
            controller.run_algorithm(Morphological.erosion_steps, se)

        For multi-SE algorithms (convex hull, skeleton), call this once
        per SE pass and pass all recorders together to _build_player().
        """
        if self._image is None:
            self.error.emit("No image loaded.")
            return

        try:
            recorder = Recorder()
            recorder.record(algorithm_fn(self._image, se))
            self._build_player([recorder])
        except Exception as e:
            self.error.emit(f"Algorithm failed: {e}")
