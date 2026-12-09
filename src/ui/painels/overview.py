import numpy as np
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap, QPainter, QPen, QColor, QFont, QBrush

from pdi import MorphStep, StageKind


# ---------------------------------------------------------------------------
# Paleta de cores por stage
# ---------------------------------------------------------------------------
STAGE_COLOR = {
    StageKind.POSITION:   QColor("#89b4fa"),  # azul
    StageKind.FIT_CHECK:  QColor("#a6e3a1"),  # verde
    StageKind.HIT_CHECK:  QColor("#f9e2af"),  # amarelo
    StageKind.MISS_CHECK: QColor("#f38ba8"),  # vermelho
    StageKind.WRITE:      QColor("#cba6f7"),  # roxo
    StageKind.ITERATION:  QColor("#94e2d5"),  # teal
    StageKind.COMPLETE:   QColor("#a6e3a1"),  # verde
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


def _to_pixmap(arr: np.ndarray) -> QPixmap:
    """ndarray grayscale uint8 → QPixmap."""
    h, w = arr.shape
    img = np.ascontiguousarray(arr.astype(np.uint8))
    qimg = QImage(img.data, w, h, w, QImage.Format.Format_Grayscale8)
    return QPixmap.fromImage(qimg)


def _scale_pixelart(pixmap: QPixmap, max_w: int, max_h: int) -> QPixmap:
    """Escala sem interpolação (pixel art) mantendo proporção."""
    return pixmap.scaled(
        max_w, max_h,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.FastTransformation,
    )


def _draw_crosshair(pixmap: QPixmap, pos: tuple, img_size: tuple, color: QColor) -> QPixmap:
    """
    Desenha uma cruz (+) centrada no pixel (row, col).
    Muito mais legível do que um retângulo sobre pixel pequeno.
    """
    if pos == (-1, -1):
        return pixmap

    row, col = pos
    img_h, img_w = img_size
    pw, ph = pixmap.width(), pixmap.height()

    sx = pw / img_w
    sy = ph / img_h

    cx = int(col * sx + sx / 2)
    cy = int(row * sy + sy / 2)
    arm = max(int(max(sx, sy) * 0.9), 4)

    result = pixmap.copy()
    painter = QPainter(result)
    pen = QPen(color, 2, Qt.PenStyle.SolidLine)
    painter.setPen(pen)
    # horizontal
    painter.drawLine(cx - arm, cy, cx + arm, cy)
    # vertical
    painter.drawLine(cx, cy - arm, cx, cy + arm)
    # quadrado em volta do pixel
    cell_w = max(int(sx), 2)
    cell_h = max(int(sy), 2)
    px = int(col * sx)
    py = int(row * sy)
    pen2 = QPen(color, 1, Qt.PenStyle.DotLine)
    painter.setPen(pen2)
    painter.drawRect(px, py, cell_w, cell_h)
    painter.end()
    return result


class _PixelImageView(QWidget):
    """
    Exibe uma imagem (ndarray) com título, escalada em pixel art.
    Suporta crosshair colorido sobre o pixel atual.
    """

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setMinimumSize(160, 160)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(4)

        self._title_lbl = QLabel(title)
        self._title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title_lbl.setStyleSheet(
            "color: #6c7086; font-size: 10px; font-weight: 600; "
            "text-transform: uppercase; letter-spacing: 1px;"
        )

        self._img_lbl = QLabel()
        self._img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        root.addWidget(self._title_lbl)
        root.addWidget(self._img_lbl, stretch=1)

        self._base: QPixmap | None = None
        self._img_size: tuple = (1, 1)
        self._pos: tuple = (-1, -1)
        self._color: QColor | None = None

    def set_image(self, arr: np.ndarray) -> None:
        self._img_size = arr.shape[:2]
        self._base = _to_pixmap(arr)
        self._pos = (-1, -1)
        self._color = None
        self._render()

    def set_highlight(self, pos: tuple, color: QColor) -> None:
        self._pos = pos
        self._color = color
        self._render()

    def clear_highlight(self) -> None:
        self._pos = (-1, -1)
        self._color = None
        self._render()

    def _render(self) -> None:
        if self._base is None:
            return
        w = self._img_lbl.width() or 160
        h = self._img_lbl.height() or 160
        pix = _scale_pixelart(self._base, w, h)
        if self._color and self._pos != (-1, -1):
            pix = _draw_crosshair(pix, self._pos, self._img_size, self._color)
        self._img_lbl.setPixmap(pix)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render()


class _SEView(QWidget):
    """
    Exibe o elemento estruturante como grade colorida com legenda.
    Verde = objeto (1), Vermelho = fundo (0), Cinza = don't care (-1/False).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(90, 90)
        self.setMaximumWidth(160)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(4)

        title = QLabel("Elem. Estruturante")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "color: #6c7086; font-size: 10px; font-weight: 600; "
            "text-transform: uppercase; letter-spacing: 1px;"
        )

        self._canvas = QLabel()
        self._canvas.setAlignment(Qt.AlignmentFlag.AlignCenter)

        legend = QLabel("■ objeto   ■ fundo   · don't care")
        legend.setAlignment(Qt.AlignmentFlag.AlignCenter)
        legend.setStyleSheet("font-size: 9px; color: #585b70;")

        root.addWidget(title)
        root.addWidget(self._canvas, stretch=1)
        root.addWidget(legend)

        self._se: np.ndarray | None = None

    def set_se(self, se: np.ndarray | None) -> None:
        self._se = se
        self._render()

    def _render(self) -> None:
        if self._se is None:
            self._canvas.clear()
            return

        se = self._se
        # normaliza para int para suportar bool e int8
        if se.dtype == bool:
            arr = se.astype(np.int8)
        else:
            arr = se.astype(np.int8)

        rows, cols = arr.shape
        cell = min((self._canvas.width() or 90) // max(cols, 1),
                   (self._canvas.height() or 90) // max(rows, 1),
                   40)
        cell = max(cell, 20)
        pad = 2

        pw = cols * (cell + pad) + pad
        ph = rows * (cell + pad) + pad
        pixmap = QPixmap(pw, ph)
        pixmap.fill(QColor("#181825"))

        painter = QPainter(pixmap)
        font = QFont("monospace", max(cell // 3, 8), QFont.Weight.Bold)
        painter.setFont(font)

        for r in range(rows):
            for c in range(cols):
                x = pad + c * (cell + pad)
                y = pad + r * (cell + pad)
                val = int(arr[r, c])

                if val == 1:        # objeto
                    bg = QColor("#1e4620")
                    border = QColor("#a6e3a1")
                    text = "1"
                    tc = QColor("#a6e3a1")
                elif val == 0:      # fundo
                    bg = QColor("#4a1020")
                    border = QColor("#f38ba8")
                    text = "0"
                    tc = QColor("#f38ba8")
                else:               # don't care (-1 ou False→0 mas já tratado)
                    bg = QColor("#2a2a3e")
                    border = QColor("#45475a")
                    text = "·"
                    tc = QColor("#585b70")

                painter.fillRect(x, y, cell, cell, QBrush(bg))
                pen = QPen(border, 1)
                painter.setPen(pen)
                painter.drawRect(x, y, cell, cell)
                painter.setPen(QPen(tc))
                painter.drawText(x, y, cell, cell, Qt.AlignmentFlag.AlignCenter, text)

        painter.end()
        self._canvas.setPixmap(pixmap)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render()


class _StageIndicator(QWidget):
    """
    Barra colorida que indica o stage atual com nome e decisão.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(36)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(10)

        self._dot = QLabel("●")
        self._dot.setFixedWidth(16)
        self._dot.setStyleSheet("color: #6c7086; font-size: 14px;")

        self._stage_lbl = QLabel("—")
        self._stage_lbl.setStyleSheet("font-weight: 600; font-size: 13px;")

        self._decision_lbl = QLabel("")
        self._decision_lbl.setStyleSheet("font-size: 12px; color: #6c7086;")
        self._decision_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        layout.addWidget(self._dot)
        layout.addWidget(self._stage_lbl, stretch=1)
        layout.addWidget(self._decision_lbl)

    def update(self, stage: StageKind, pos: tuple, decision: bool | None, label: str) -> None:
        color = STAGE_COLOR.get(stage, QColor("#6c7086"))
        name = STAGE_LABEL.get(stage, stage.name if stage else "—")

        self._dot.setStyleSheet(f"color: {color.name()}; font-size: 14px;")
        self._stage_lbl.setText(name)
        self._stage_lbl.setStyleSheet(f"font-weight: 600; font-size: 13px; color: {color.name()};")

        if decision is True:
            self._decision_lbl.setText("✓  sim")
            self._decision_lbl.setStyleSheet("font-size: 12px; color: #a6e3a1;")
        elif decision is False:
            self._decision_lbl.setText("✗  não")
            self._decision_lbl.setStyleSheet("font-size: 12px; color: #f38ba8;")
        elif pos != (-1, -1):
            self._decision_lbl.setText(f"({pos[0]}, {pos[1]})")
            self._decision_lbl.setStyleSheet("font-size: 12px; color: #6c7086;")
        else:
            self._decision_lbl.setText("")


class OverviewPanel(QWidget):
    """
    Painel principal — visão geral da operação morfológica.

    Layout:
      ┌─────────────────────────────────────────────────────┐
      │  [stage indicator — cor + nome + decisão]           │
      ├──────────────┬──────────────┬────────────────────── │
      │   Original   │    Output    │  Elem. Estruturante   │
      │   (pixel art)│  (pixel art) │   (grade colorida)    │
      └──────────────┴──────────────┴───────────────────────┘
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        # indicador de stage
        self._stage_bar = _StageIndicator()
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #313244;")

        # três views lado a lado
        views_row = QHBoxLayout()
        views_row.setSpacing(10)

        self._view_orig   = _PixelImageView("Original")
        self._view_out    = _PixelImageView("Saída")
        self._view_se     = _SEView()

        views_row.addWidget(self._view_orig,  stretch=3)
        views_row.addWidget(self._view_out,   stretch=3)
        views_row.addWidget(self._view_se,    stretch=2)

        root.addWidget(self._stage_bar)
        root.addWidget(sep)
        root.addLayout(views_row, stretch=1)

    # ------------------------------------------------------------------

    def set_original(self, img: np.ndarray) -> None:
        self._view_orig.set_image(img)

    def update_step(self, step: MorphStep) -> None:
        # output
        self._view_out.set_image(step.current_output)

        # SE
        self._view_se.set_se(step.se_array)

        # highlight
        color = STAGE_COLOR.get(step.stage)
        if color and step.position != (-1, -1):
            self._view_orig.set_highlight(step.position, color)
            self._view_out.set_highlight(step.position, color)
        else:
            self._view_orig.clear_highlight()
            self._view_out.clear_highlight()

        # indicador de stage
        self._stage_bar.update(step.stage, step.position, step.decision, step.label)
