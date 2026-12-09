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
        self.player: Player

        # Timer drives auto-advance during play()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    # === Privados ===
    def _is_player_none(self) -> bool:
        return self._player is None

    def _build_player(self, records: list[Recorder]):
        self._player = Player(records)
        self.ready.emit()

    def _tick(self) -> None:
        self.advance()

    # === propertys ===
    @property
    def current_step(self):
        return self._player.current_step

    # === image loading ===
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

    # === Execution commands ===
    def play(self) -> None:
        if self._is_player_none():
            return

        self._player.play()
        interval_ms = int(1000 / max(self._player.speed, 0.1))
        self._timer.start(interval_ms)
        self.playback_state.emit(True)

    def pause(self) -> None:
        if self._is_player_none():
            return

        self._player.pause()
        self._timer.stop()
        self.playback_state.emit(False)

    def advance(self):
        if self._is_player_none():
            return

        self._player.advance()

    def go_back(self):
        if self._is_player_none():
            return

        self._player.go_back()

    def skip_forward(self):
        if self._is_player_none():
            return

        self._player.skip_forward()

    def skip_back(self):
        if self._is_player_none():
            return

        self._player.go_back()

    def go_to_start(self):
        if self._is_player_none():
            return

        self._player.go_to_start()

    def go_to_end(self):
        if self._is_player_none():
            return

        self._player.go_to_end()

    def select_step(self, i: int):
        if self._is_player_none():
            return

        self._player.select_iteration(i)

    def change_part(self, i: int):
        if self._is_player_none():
            return

        self._player.change_parts(i)

    def set_speed(self, fps: float):
        if self._is_player_none():
            return

        self._player.set_speed(fps)
