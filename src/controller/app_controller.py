from PyQt6.QtCore import QObject, QTimer, pyqtSignal
from PyQt6.QtWidgets import QFileDialog

from pdi import MorphStep
from src.animator.recorder import Recorder
from src.animator.player import Player


class AppController(QObject):
    # --- Signals (controller → UI) ---
    ready = pyqtSignal()         # recording done, player loaded
    image_loaded = pyqtSignal()  # imagem carregada com sucesso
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
    def _is_player_none(self) -> bool:
        return self._player is None

    def _build_player(self, records: list[Recorder]):
        self._player = Player(records)
        self.ready.emit()

    def _tick(self) -> None:
        self.advance()

    # === propertys ===
    @property
    def player(self) -> Player | None:
        return self._player

    @property
    def image(self):
        """Imagem carregada (ndarray). Usada pelos painéis via MainWindow."""
        return self._image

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
            self.image_loaded.emit()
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
    def run_algorithm(self, algorithm_fn, se=None) -> None:
        """
        Grava o gerador de steps e carrega no player.

        algorithm_fn deve ter assinatura:
            fn(img, se)   — erosion, dilation, opening, closing
            fn(img)       — skeleton, convex_hull, thinning, pruning
        se=None → chama fn(img); se!=None → chama fn(img, se).
        """
        if self._image is None:
            self.error.emit("No image loaded.")
            return

        try:
            from pdi import Image as PdiImage
            MAX_SIZE = 64
            img = self._image
            h, w = img.shape[:2]
            img = PdiImage.crop_to_max(img, MAX_SIZE)
            nh, nw = img.shape[:2]
            if (nh, nw) != (h, w):
                self.error.emit(
                    f"Imagem redimensionada de {w}×{h} → {nw}×{nh}px "
                    f"(limite: {MAX_SIZE}px por lado)."
                )

            gen = algorithm_fn(img, se) if se is not None else algorithm_fn(img)
            recorder = Recorder()
            recorder.record(gen)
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

    def _emit_step(self) -> None:
        """Emite step_changed com o step atual — chamado após qualquer navegação."""
        step = self._player.current_step
        if step:
            self.step_changed.emit(step)

    def advance(self):
        if self._is_player_none():
            return
        self._player.advance()
        self._emit_step()

    def go_back(self):
        if self._is_player_none():
            return
        self._player.go_back()
        self._emit_step()

    def skip_forward(self):
        if self._is_player_none():
            return
        self._player.skip_forward()
        self._emit_step()

    def skip_back(self):
        if self._is_player_none():
            return
        self._player.skip_back()
        self._emit_step()

    def go_to_start(self):
        if self._is_player_none():
            return
        self._player.go_to_start()
        self._emit_step()

    def go_to_end(self):
        if self._is_player_none():
            return
        self._player.go_to_end()
        self._emit_step()

    def select_step(self, i: int):
        if self._is_player_none():
            return
        self._player.select_iteration(i)
        self._emit_step()

    def change_part(self, i: int):
        if self._is_player_none():
            return
        self._player.change_parts(i)
        self.part_changed.emit(i)

    def set_speed(self, fps: float):
        if self._is_player_none():
            return

        self._player.set_speed(fps)
