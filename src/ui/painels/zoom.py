import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QFont, QPen, QBrush

from pdi import MorphStep, StageKind


STAGE_COLOR = {
    StageKind.POSITION:   "#89b4fa",
    StageKind.FIT_CHECK:  "#a6e3a1",
    StageKind.HIT_CHECK:  "#f9e2af",
    StageKind.MISS_CHECK: "#f38ba8",
    StageKind.WRITE:      "#cba6f7",
    StageKind.ITERATION:  "#94e2d5",
    StageKind.COMPLETE:   "#a6e3a1",
}

STAGE_LABEL = {
    StageKind.POSITION:   "Posicionando SE",
    StageKind.FIT_CHECK:  "Verificando encaixe",
    StageKind.HIT_CHECK:  "Verificando hit",
    StageKind.MISS_CHECK: "Verificando miss",
    StageKind.WRITE:      "Escrevendo pixel",
    StageKind.ITERATION:  "Iteração",
    StageKind.COMPLETE:   "Concluído",
}


class _NeighGrid(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._nb: np.ndarray | None = None
        self._se: np.ndarray | None = None

    def set_data(self, nb, se) -> None:
        self._nb = nb
        self._se = se
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#181825"))

        if self._nb is None or self._se is None:
            p.setPen(QColor("#45475a"))
            p.setFont(QFont("sans-serif", 11))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "sem dados\npara exibir")
            p.end()
            return

        rows, cols = self._nb.shape
        gap = 5
        cell = min(
            (self.width()  - gap) // max(cols, 1) - gap,
            (self.height() - gap) // max(rows, 1) - gap,
            72,
        )
        cell = max(cell, 24)

        total_w = cols * (cell + gap) - gap
        total_h = rows * (cell + gap) - gap
        ox = (self.width()  - total_w) // 2
        oy = (self.height() - total_h) // 2

        se_int = self._se.astype(np.int8)
        cr, cc = rows // 2, cols // 2

        vf = QFont("monospace", max(cell // 3, 10), QFont.Weight.Bold)
        sf = QFont("monospace", max(cell // 5, 8))

        for r in range(rows):
            for c in range(cols):
                x = ox + c * (cell + gap)
                y = oy + r * (cell + gap)
                pv = int(self._nb[r, c])
                sv = int(se_int[r, c])

                g = pv
                p.fillRect(x, y, cell, cell, QBrush(QColor(g, g, g)))

                if sv == 1:
                    ov = QColor("#1e4620"); ov.setAlpha(120)
                    bd, sym, sc = "#a6e3a1", "1", "#a6e3a1"
                elif sv == 0:
                    ov = QColor("#4a1020"); ov.setAlpha(120)
                    bd, sym, sc = "#f38ba8", "0", "#f38ba8"
                else:
                    ov = QColor("#252535"); ov.setAlpha(90)
                    bd, sym, sc = "#45475a", "·", "#585b70"

                p.fillRect(x, y, cell, cell, QBrush(ov))
                p.setPen(QPen(QColor(bd), 1))
                p.drawRect(x + 1, y + 1, cell - 2, cell - 2)

                if r == cr and c == cc:
                    p.setPen(QPen(QColor("#89b4fa"), 3))
                    p.drawRect(x + 2, y + 2, cell - 4, cell - 4)

                tc = QColor("#111") if g > 160 else QColor("#eee")
                p.setPen(QPen(tc))
                p.setFont(vf)
                p.drawText(x, y, cell, cell, Qt.AlignmentFlag.AlignCenter, str(pv))

                ssz = max(cell // 4, 9)
                p.setPen(QPen(QColor(sc)))
                p.setFont(sf)
                p.drawText(
                    x + cell - ssz - 2, y + cell - ssz - 2,
                    ssz, ssz, Qt.AlignmentFlag.AlignCenter, sym,
                )
        p.end()


class DetailPanel(QWidget):
    """
    Painel direito — vizinhança + badge de stage + iteração.
    Largura mínima 300px para não ficar espremido.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(300)
        self.setStyleSheet("background-color:#1e1e2e;")
        self._last: MorphStep | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        # título
        title = QLabel("DETALHE – VIZINHANÇA")
        title.setStyleSheet(
            "color:#6c7086; font-size:10px; font-weight:700; letter-spacing:2px;"
        )
        root.addWidget(title)

        # badge: ● Stage  +  k=N SE=M à direita
        badge_row = QHBoxLayout()
        badge_row.setSpacing(8)
        self._dot = QLabel("●")
        self._dot.setFixedWidth(18)
        self._dot.setStyleSheet("font-size:16px; color:#6c7086;")
        self._stage_lbl = QLabel("—")
        self._stage_lbl.setStyleSheet("font-size:16px; font-weight:700; color:#6c7086;")
        self._iter_lbl = QLabel("")
        self._iter_lbl.setStyleSheet("font-size:12px; color:#585b70;")
        self._iter_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        badge_row.addWidget(self._dot)
        badge_row.addWidget(self._stage_lbl, stretch=1)
        badge_row.addWidget(self._iter_lbl)
        root.addLayout(badge_row)

        # decisão
        self._dec_lbl = QLabel("")
        self._dec_lbl.setStyleSheet("font-size:13px; color:#6c7086;")
        root.addWidget(self._dec_lbl)

        root.addWidget(_sep())

        # grade de vizinhança — ocupa o espaço restante
        self._grid = _NeighGrid()
        self._grid.setMinimumHeight(200)
        root.addWidget(self._grid, stretch=1)

        root.addWidget(_sep())

        # legenda
        leg = QLabel(
            "<span style='color:#a6e3a1'>■</span> objeto (1) &nbsp;"
            "<span style='color:#f38ba8'>■</span> fundo (0) &nbsp;"
            "<span style='color:#585b70'>■</span> don't care"
        )
        leg.setTextFormat(Qt.TextFormat.RichText)
        leg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        leg.setStyleSheet("font-size:10px; color:#585b70;")
        root.addWidget(leg)

    # ------------------------------------------------------------------

    def update_step(self, step: MorphStep) -> None:
        self._last = step
        color = STAGE_COLOR.get(step.stage, "#6c7086")
        name  = STAGE_LABEL.get(step.stage, step.stage.name if step.stage else "—")

        self._dot.setStyleSheet(f"font-size:16px; color:{color};")
        self._stage_lbl.setText(name)
        self._stage_lbl.setStyleSheet(f"font-size:16px; font-weight:700; color:{color};")

        # índice de iteração
        if step.iteration_k is not None:
            k_text = f"k = {step.iteration_k}"
            if step.se_index is not None:
                k_text += f"  SE = {step.se_index}"
            if step.phase:
                k_text = f"{step.phase}  {k_text}"
            self._iter_lbl.setText(k_text)
        else:
            self._iter_lbl.setText("")

        # decisão
        if step.decision is True:
            self._dec_lbl.setText("✓  Encaixou")
            self._dec_lbl.setStyleSheet("font-size:13px; color:#a6e3a1;")
        elif step.decision is False:
            self._dec_lbl.setText("✗  Não encaixou")
            self._dec_lbl.setStyleSheet("font-size:13px; color:#f38ba8;")
        elif step.position != (-1, -1):
            r, c = step.position
            self._dec_lbl.setText(f"pixel ({r}, {c})")
            self._dec_lbl.setStyleSheet("font-size:12px; color:#585b70;")
        else:
            self._dec_lbl.setText(step.label)
            self._dec_lbl.setStyleSheet("font-size:10px; color:#585b70;")

        self._grid.set_data(step.neighborhood, step.se_array)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._last:
            self._grid.set_data(self._last.neighborhood, self._last.se_array)


def _sep() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setStyleSheet("color:#313244; max-height:1px;")
    return f
