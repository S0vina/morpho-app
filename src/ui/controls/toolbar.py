from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QSlider, QLabel, QFrame,
)
from PyQt6.QtCore import Qt
from src.controller import AppController

# Mapeamento de ícones legíveis — texto largo o suficiente para não ser cortado
_BTN_ICONS = {
    "start":    ("⏏", "Ir ao início"),
    "skipback": ("⏮", "Voltar 5 steps"),
    "back":     ("◀", "Voltar 1 step"),
    "play":     ("▶", "Play / Pause"),
    "advance":  ("▶|", "Avançar 1 step"),
    "skipfwd":  ("⏭", "Avançar 5 steps"),
    "end":      ("⏏", "Ir ao fim"),
}


class Toolbar(QWidget):
    """
    Barra inferior — RUN + playback + step scrubber + velocidade.
    Botões com tamanho generoso para não cortar ícones.
    """

    def __init__(self, controller: AppController) -> None:
        super().__init__()
        self.controller = controller
        self.setFixedHeight(58)
        self.setStyleSheet(
            "background-color:#181825; border-top:1px solid #313244;"
        )
        self._build()

    def _build(self) -> None:
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 8, 14, 8)
        row.setSpacing(8)

        # --- RUN ---
        self.btn_run = QPushButton("▶  RUN")
        self.btn_run.setFixedSize(96, 38)
        self.btn_run.setStyleSheet(
            "QPushButton{background:#1e4620;color:#a6e3a1;"
            "border:1px solid #a6e3a1;border-radius:7px;"
            "font-size:14px;font-weight:700;padding:0 6px;}"
            "QPushButton:hover{background:#2a5c2e;}"
            "QPushButton:pressed{background:#a6e3a1;color:#1e1e2e;}"
            "QPushButton:disabled{background:#1e1e2e;color:#313244;border-color:#313244;}"
        )
        row.addWidget(self.btn_run)
        row.addWidget(_vsep())

        # --- Playback ---
        # Botões 44×38 — largura suficiente para todos os ícones unicode
        self.btn_start    = _pb("⏏", "Ir ao início")
        self.btn_skipback = _pb("⏮", "Voltar 5")
        self.btn_back     = _pb("◀", "Voltar 1")
        self.btn_play     = _pb("▶", "Play/Pause")
        self.btn_advance  = _pb("▶|", "Avançar 1")
        self.btn_skipfwd  = _pb("⏭", "Avançar 5")
        self.btn_end      = _pb("⏏", "Ir ao fim")

        for b in [self.btn_start, self.btn_skipback, self.btn_back,
                  self.btn_play, self.btn_advance,
                  self.btn_skipfwd, self.btn_end]:
            row.addWidget(b)

        row.addWidget(_vsep())

        # --- Step scrubber ---
        step_lbl = QLabel("Step:")
        step_lbl.setStyleSheet("color:#6c7086; font-size:11px;")
        self.scrubber = QSlider(Qt.Orientation.Horizontal)
        self.scrubber.setRange(0, 0)
        self.scrubber.setMinimumWidth(180)
        self.pos_label = QLabel("0 / 0")
        self.pos_label.setStyleSheet("color:#6c7086; font-size:11px;")
        self.pos_label.setFixedWidth(60)

        row.addWidget(step_lbl)
        row.addWidget(self.scrubber, stretch=1)
        row.addWidget(self.pos_label)

        row.addWidget(_vsep())

        # --- Velocidade ---
        vel_lbl = QLabel("Velocidade:")
        vel_lbl.setStyleSheet("color:#6c7086; font-size:11px;")
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(1, 20)
        self.speed_slider.setValue(3)
        self.speed_slider.setFixedWidth(120)
        self.speed_val = QLabel("3/s")
        self.speed_val.setStyleSheet("color:#6c7086; font-size:11px;")
        self.speed_val.setFixedWidth(30)

        row.addWidget(vel_lbl)
        row.addWidget(self.speed_slider)
        row.addWidget(self.speed_val)

        # conexões
        self.btn_start.clicked.connect(self.controller.go_to_start)
        self.btn_skipback.clicked.connect(self.controller.skip_back)
        self.btn_back.clicked.connect(self.controller.go_back)
        self.btn_play.clicked.connect(self._on_play_pause)
        self.btn_advance.clicked.connect(self.controller.advance)
        self.btn_skipfwd.clicked.connect(self.controller.skip_forward)
        self.btn_end.clicked.connect(self.controller.go_to_end)
        self.scrubber.valueChanged.connect(self.controller.select_step)
        self.speed_slider.valueChanged.connect(self._on_speed)

    # ------------------------------------------------------------------

    def _on_play_pause(self) -> None:
        if not self.controller._is_player_none() and self.controller.player.is_playing:
            self.controller.pause()
        else:
            self.controller.play()

    def _on_speed(self, v: int) -> None:
        self.speed_val.setText(f"{v}/s")
        self.controller.set_speed(float(v))

    # ------------------------------------------------------------------

    def set_controls_enabled(self, enabled: bool) -> None:
        for w in [self.btn_start, self.btn_skipback, self.btn_back,
                  self.btn_play, self.btn_advance, self.btn_skipfwd,
                  self.btn_end, self.scrubber, self.speed_slider]:
            w.setEnabled(enabled)

    def set_playing(self, playing: bool) -> None:
        self.btn_play.setText("⏸" if playing else "▶")

    def reset_scrubber(self, total: int) -> None:
        self.scrubber.blockSignals(True)
        self.scrubber.setRange(0, max(total - 1, 0))
        self.scrubber.setValue(0)
        self.scrubber.blockSignals(False)
        self.pos_label.setText(f"1 / {total}")

    def update_scrubber(self, index: int) -> None:
        self.scrubber.blockSignals(True)
        self.scrubber.setValue(index)
        self.scrubber.blockSignals(False)
        total = self.scrubber.maximum() + 1
        self.pos_label.setText(f"{index + 1} / {total}")


# ------------------------------------------------------------------

def _pb(text: str, tooltip: str = "") -> QPushButton:
    """Botão de playback — largo o suficiente para não cortar ícones unicode."""
    b = QPushButton(text)
    b.setFixedSize(44, 38)
    b.setToolTip(tooltip)
    b.setStyleSheet(
        "QPushButton{font-size:16px; padding:0;}"
    )
    return b

def _vsep() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.VLine)
    f.setFixedWidth(1)
    f.setStyleSheet("color:#313244;")
    return f
