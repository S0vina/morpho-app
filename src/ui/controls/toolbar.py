from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QSlider,
    QLabel,
    QComboBox,
)
from PyQt6.QtCore import Qt
from src.controller import AppController


class Toolbar(QWidget):
    """
    Bottom control bar. Sends user intent to the controller.
    Never talks to panels or the player directly.
    """

    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        self._setup_ui()
        self._connect_buttons()

    def _setup_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(6)

        root.addLayout(self._build_top_row())
        root.addLayout(self._build_scrubber_row())

    def _build_top_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(6)

        # Open image
        self.btn_open = QPushButton("Open Image")

        # Algorithm selector
        self.algo_selector = QComboBox()
        self.algo_selector.addItems(
            [
                "Erosion",
                "Dilation",
                "Opening",
                "Closing",
                "Hit-or-Miss",
                "Convex Hull",
                "Skeleton",
            ]
        )

        # Run button
        self.btn_run = QPushButton("Run")

        # Separator space
        spacer = QWidget()
        spacer.setFixedWidth(16)

        # Playback buttons
        self.btn_start = QPushButton("|◀")
        self.btn_skipback = QPushButton("◀◀")
        self.btn_back = QPushButton("◀")
        self.btn_play = QPushButton("▶")
        self.btn_advance = QPushButton("▶")
        self.btn_skipfwd = QPushButton("▶▶")
        self.btn_end = QPushButton("▶|")

        # Fix sizes for icon buttons
        for btn in [
            self.btn_start,
            self.btn_skipback,
            self.btn_back,
            self.btn_play,
            self.btn_advance,
            self.btn_skipfwd,
            self.btn_end,
        ]:
            btn.setFixedWidth(40)

        # Speed
        speed_label = QLabel("Speed:")
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(1, 20)  # 1–20 steps/sec
        self.speed_slider.setValue(3)
        self.speed_slider.setFixedWidth(100)
        self.speed_label_val = QLabel("3 s/s")
        self.speed_label_val.setFixedWidth(36)

        # Part selector (hidden for single-SE algorithms)
        self.part_label = QLabel("SE Pass:")
        self.part_selector = QComboBox()
        self.part_label.hide()
        self.part_selector.hide()

        row.addWidget(self.btn_open)
        row.addWidget(self.algo_selector)
        row.addWidget(self.btn_run)
        row.addWidget(spacer)
        row.addWidget(self.btn_start)
        row.addWidget(self.btn_skipback)
        row.addWidget(self.btn_back)
        row.addWidget(self.btn_play)
        row.addWidget(self.btn_advance)
        row.addWidget(self.btn_skipfwd)
        row.addWidget(self.btn_end)
        row.addWidget(spacer)
        row.addWidget(speed_label)
        row.addWidget(self.speed_slider)
        row.addWidget(self.speed_label_val)
        row.addStretch()
        row.addWidget(self.part_label)
        row.addWidget(self.part_selector)

        return row

    def _build_scrubber_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(6)

        self.step_label = QLabel("Step:")
        self.scrubber = QSlider(Qt.Orientation.Horizontal)
        self.scrubber.setRange(0, 0)
        self.pos_label = QLabel("0 / 0")
        self.pos_label.setFixedWidth(70)

        row.addWidget(self.step_label)
        row.addWidget(self.scrubber, stretch=1)
        row.addWidget(self.pos_label)

        return row

    # ------------------------------------------------------------------
    # Button connections
    # ------------------------------------------------------------------

    def _connect_buttons(self) -> None:
        self.btn_open.clicked.connect(self.controller.request_image_dialog)
        self.btn_run.clicked.connect(self._on_run)

        self.btn_start.clicked.connect(self.controller.go_to_start)
        self.btn_skipback.clicked.connect(self.controller.skip_back)
        self.btn_back.clicked.connect(self.controller.go_back)
        self.btn_play.clicked.connect(self._on_play_pause)
        self.btn_advance.clicked.connect(self.controller.advance)
        self.btn_skipfwd.clicked.connect(self.controller.skip_forward)
        self.btn_end.clicked.connect(self.controller.go_to_end)

        self.scrubber.valueChanged.connect(self.controller.select_step)
        self.speed_slider.valueChanged.connect(self._on_speed_changed)
        self.part_selector.currentIndexChanged.connect(self.controller.change_part)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_play_pause(self) -> None:
        if self.controller._is_player_none and self.controller.player.is_playing:
            self.controller.pause()
        else:
            self.controller.play()

    def _on_run(self) -> None:
        """
        Placeholder — will open SE configuration dialog,
        then call controller.run_algorithm() with chosen algo + SE.
        """
        pass

    def _on_speed_changed(self, value: int) -> None:
        self.speed_label_val.setText(f"{value} s/s")
        self.controller.set_speed(float(value))

    # ------------------------------------------------------------------
    # Called by MainWindow
    # ------------------------------------------------------------------

    def set_controls_enabled(self, enabled: bool) -> None:
        """Enable or disable all playback controls."""
        for widget in [
            self.btn_start,
            self.btn_skipback,
            self.btn_back,
            self.btn_play,
            self.btn_advance,
            self.btn_skipfwd,
            self.btn_end,
            self.scrubber,
            self.speed_slider,
            self.btn_run,
        ]:
            widget.setEnabled(enabled)

    def set_playing(self, playing: bool) -> None:
        """Toggle play button appearance."""
        self.btn_play.setText("⏸" if playing else "▶")

    def reset_scrubber(self, total: int) -> None:
        """Called when a new recording is loaded."""
        self.scrubber.blockSignals(True)
        self.scrubber.setRange(0, max(total - 1, 0))
        self.scrubber.setValue(0)
        self.scrubber.blockSignals(False)
        self.pos_label.setText(f"1 / {total}")

    def update_scrubber(self, index: int) -> None:
        """Called on every step change."""
        self.scrubber.blockSignals(True)
        self.scrubber.setValue(index)
        self.scrubber.blockSignals(False)
        total = self.scrubber.maximum() + 1
        self.pos_label.setText(f"{index + 1} / {total}")

    def show_part_selector(self, parts: list[str]) -> None:
        """Reveal SE pass selector for multi-SE algorithms."""
        self.part_selector.blockSignals(True)
        self.part_selector.clear()
        self.part_selector.addItems(parts)
        self.part_selector.blockSignals(False)
        self.part_label.show()
        self.part_selector.show()

    def hide_part_selector(self) -> None:
        self.part_label.hide()
        self.part_selector.hide()
