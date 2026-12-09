from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStatusBar, QMessageBox,
)
from PyQt6.QtCore import Qt

from src.controller.app_controller import AppController
from src.ui.painels.canvas import ImageCanvas
from src.ui.painels.zoom import DetailPanel
from src.ui.controls.toolbar import Toolbar
from src.ui.controls.sidebar import Sidebar
from pdi import Morphology, StructElement, MorphologicalOpsSteps


class MainWindow(QMainWindow):
    """
    Layout:
      ┌──────────┬─────────────────────────┬──────────────┐
      │ Sidebar  │      ImageCanvas        │ DetailPanel  │
      │ (200px)  │   (flex, overlay)       │  (240px+)    │
      └──────────┴─────────────────────────┴──────────────┘
                 └──────────── Toolbar ────────────────────┘
    """

    def __init__(self, controller: AppController):
        super().__init__()
        self.controller = controller

        self.setWindowTitle("Morpho — Morphological Operations Visualizer")
        self.setMinimumSize(1100, 680)
        self.resize(1400, 820)

        self._build_ui()
        self._connect_signals()

        self.toolbar.set_controls_enabled(False)
        self.toolbar.btn_run.setEnabled(False)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.sidebar = Sidebar(self.controller)
        self.canvas  = ImageCanvas(self.controller)
        self.detail  = DetailPanel()
        self.toolbar = Toolbar(self.controller)

        # linha central: sidebar | canvas | detail
        center_row = QHBoxLayout()
        center_row.setContentsMargins(0, 0, 0, 0)
        center_row.setSpacing(0)
        center_row.addWidget(self.sidebar)
        center_row.addWidget(self.canvas,  stretch=1)
        center_row.addWidget(self.detail)

        # root: centro + toolbar
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addLayout(center_row, stretch=1)
        root.addWidget(self.toolbar)

        self.setCentralWidget(central)

        # conecta Run ao handler aqui (precisa de sidebar)
        self.toolbar.btn_run.clicked.connect(self._on_run)

        # status bar
        self.status = QStatusBar()
        self.status.setStyleSheet("background-color: #181825; color: #6c7086; font-size: 11px;")
        self.setStatusBar(self.status)
        self.status.showMessage("Abra uma imagem para começar.")

    # ------------------------------------------------------------------
    # Signals
    # ------------------------------------------------------------------

    def _connect_signals(self) -> None:
        self.controller.image_loaded.connect(self._on_image_loaded)
        self.controller.ready.connect(self._on_ready)
        self.controller.step_changed.connect(self._on_step_changed)
        self.controller.playback_state.connect(self._on_playback_state)
        self.controller.error.connect(self._on_error)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_image_loaded(self) -> None:
        self.toolbar.btn_run.setEnabled(True)
        self.canvas.set_original(self.controller.image)
        self.status.showMessage("Imagem carregada. Selecione o algoritmo e pressione RUN.")

    def _on_ready(self) -> None:
        self.toolbar.set_controls_enabled(True)
        self.toolbar.reset_scrubber(self.controller.player.total_steps)
        step = self.controller.current_step
        if step:
            self.canvas.update_step(step)
            self.detail.update_step(step)
            self.sidebar.update_se_preview(step.se_array)
        self.status.showMessage(
            f"Pronto · {self.controller.player.total_steps} steps · "
            "Use ▶ ou avance manualmente."
        )

    def _on_step_changed(self, step) -> None:
        self.canvas.update_step(step)
        self.detail.update_step(step)
        self.sidebar.update_se_preview(step.se_array)
        self.toolbar.update_scrubber(self.controller.player.step_index)

        # label no formato do mockup: Part X – Step Y/Z – Op – k=N – SE=M
        parts = [
            f"Part {self.controller.player.part_index + 1}",
            f"Step {self.controller.player.step_index + 1}/{self.controller.player.total_steps}",
            self.sidebar.selected_algo(),
        ]
        if step.iteration_k is not None:
            parts.append(f"k={step.iteration_k}")
        if step.se_index is not None:
            parts.append(f"SE={step.se_index}")
        self.status.showMessage("  –  ".join(parts))

    def _on_playback_state(self, playing: bool) -> None:
        self.toolbar.set_playing(playing)

    def _on_error(self, message: str) -> None:
        if message.startswith("Imagem redimensionada"):
            self.status.showMessage(message)
        else:
            QMessageBox.critical(self, "Erro", message)
            self.status.showMessage(f"Erro: {message}")

    # ------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------

    def _on_run(self) -> None:
        if self.controller.image is None:
            return

        # SE da sidebar
        type_map = {
            "Square":  StructElement.SQUARE,
            "Cross":   StructElement.CROSS,
            "Ellipse": StructElement.ELIPSE,
        }
        se_type = type_map.get(self.sidebar.selected_se_type(), StructElement.SQUARE)
        se_size = self.sidebar.selected_se_size()
        kernel  = StructElement.from_type(se_type, se_size)

        algo = self.sidebar.selected_algo()

        se_algos = {
            "Erosion":  Morphology.erosion_steps,
            "Dilation": Morphology.dilation_steps,
            "Opening":  Morphology.opening_steps,
            "Closing":  Morphology.closing_steps,
        }
        no_se_algos = {
            "Convex Hull": MorphologicalOpsSteps.convex_hull_steps,
            "Thinning":    MorphologicalOpsSteps.thinning_steps,
            "Skeleton":    MorphologicalOpsSteps.skeleton_steps,
            "Pruning":     MorphologicalOpsSteps.pruning_steps,
        }

        if algo in se_algos:
            self.controller.run_algorithm(se_algos[algo], kernel)
        elif algo in no_se_algos:
            self.controller.run_algorithm(no_se_algos[algo])
        else:
            QMessageBox.information(self, "Não implementado",
                                    f"'{algo}' ainda não está disponível.")
