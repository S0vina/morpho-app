import numpy as np
from PyQt6.QtWidgets import QWidget, QPushButton, QLabel
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QImage, QPixmap, QPainter, QPen, QColor, QFont


STAGE_COLOR = {
    "position":   QColor("#89b4fa"),
    "fit_check":  QColor("#a6e3a1"),
    "hit_check":  QColor("#f9e2af"),
    "miss_check": QColor("#f38ba8"),
    "write":      QColor("#cba6f7"),
    "iteration":  QColor("#94e2d5"),
    "complete":   QColor("#a6e3a1"),
}

MARGIN = 12


def _arr_to_pixmap(arr: np.ndarray) -> QPixmap:
    h, w = arr.shape
    buf = np.ascontiguousarray(arr.astype(np.uint8))
    qimg = QImage(buf.data, w, h, w, QImage.Format.Format_Grayscale8)
    return QPixmap.fromImage(qimg.copy())


class ImageCanvas(QWidget):
    """
    Canvas central com overlay.
    - Exibe _out_arr escalado (que já contém original + pixels processados)
    - Crosshair no pixel atual
    - Label de step ABAIXO da imagem (dentro do canvas)
    - Botão toggle Original ↔ Resultado no canto superior direito
    """

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setMinimumSize(300, 300)
        self.setStyleSheet("background-color:#1e1e2e;")

        # botão "Abrir imagem" (placeholder sem imagem)
        self._btn_open = QPushButton("Abrir imagem", self)
        self._btn_open.setFixedSize(140, 40)
        self._btn_open.setStyleSheet(
            "QPushButton{background:#313244;color:#cdd6f4;"
            "border:1px solid #45475a;border-radius:8px;font-size:14px;}"
            "QPushButton:hover{background:#45475a;border-color:#89b4fa;}"
        )
        self._btn_open.clicked.connect(lambda: self.controller.request_image_dialog(self))

        # botão toggle Original / Resultado
        self._btn_toggle = QPushButton("Ver original", self)
        self._btn_toggle.setFixedSize(110, 28)
        self._btn_toggle.setStyleSheet(
            "QPushButton{background:#313244;color:#cdd6f4;"
            "border:1px solid #45475a;border-radius:5px;font-size:11px;}"
            "QPushButton:hover{background:#45475a;border-color:#89b4fa;color:#89b4fa;}"
            "QPushButton:checked{background:#1a2f4a;color:#89b4fa;border-color:#89b4fa;}"
        )
        self._btn_toggle.setCheckable(True)
        self._btn_toggle.setChecked(False)
        self._btn_toggle.hide()
        self._btn_toggle.clicked.connect(self._on_toggle)

        # estado
        self._base_arr:    np.ndarray | None = None
        self._out_arr:     np.ndarray | None = None
        self._pos:         tuple = (-1, -1)
        self._stage_color: QColor | None = None
        self._label:       str = ""
        self._show_orig:   bool = False

        self._reposition()

    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------

    def set_original(self, arr: np.ndarray) -> None:
        self._base_arr  = arr.copy()
        self._out_arr   = arr.copy()
        self._pos       = (-1, -1)
        self._stage_color = None
        self._label     = ""
        self._show_orig = False
        self._btn_toggle.setChecked(False)
        self._btn_toggle.setText("Ver original")
        self._btn_open.hide()
        self._btn_toggle.show()
        self.update()

    def update_step(self, step) -> None:
        if self._base_arr is None:
            return
        self._out_arr     = step.current_output
        self._pos         = step.position
        self._stage_color = STAGE_COLOR.get(step.stage.value if step.stage else "", None)
        self._label       = step.label
        self.update()

    def _on_toggle(self, checked: bool) -> None:
        self._show_orig = checked
        self._btn_toggle.setText("Ver resultado" if checked else "Ver original")
        self.update()

    # ------------------------------------------------------------------
    # Renderização
    # ------------------------------------------------------------------

    def _img_rect(self) -> QRect:
        """Rect da imagem: centralizada, com espaço para o label abaixo."""
        if self._base_arr is None:
            return QRect()
        img_h, img_w = self._base_arr.shape
        label_h = 28   # reserva para o label de step
        avail_w = self.width()  - MARGIN * 2
        avail_h = self.height() - MARGIN * 2 - label_h
        scale   = min(avail_w / img_w, avail_h / img_h)
        dw = int(img_w * scale)
        dh = int(img_h * scale)
        ox = (self.width()  - dw) // 2
        oy = MARGIN + (avail_h - dh) // 2
        return QRect(ox, oy, dw, dh)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#1e1e2e"))

        arr = self._base_arr if self._show_orig else self._out_arr
        if arr is None:
            p.end()
            return

        r = self._img_rect()

        # imagem escalada
        pix = _arr_to_pixmap(arr).scaled(
            r.width(), r.height(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )
        p.drawPixmap(r.topLeft(), pix)

        # crosshair (só no modo resultado)
        if not self._show_orig and self._stage_color and self._pos != (-1, -1):
            img_h, img_w = self._base_arr.shape
            row, col = self._pos
            sx = r.width()  / img_w
            sy = r.height() / img_h
            cx = r.x() + int(col * sx + sx / 2)
            cy = r.y() + int(row * sy + sy / 2)
            arm = max(int(max(sx, sy) * 1.4), 6)

            pen = QPen(self._stage_color, 2)
            p.setPen(pen)
            p.drawLine(cx - arm, cy, cx + arm, cy)
            p.drawLine(cx, cy - arm, cx, cy + arm)

            cell_w = max(int(sx), 2)
            cell_h = max(int(sy), 2)
            px = r.x() + int(col * sx)
            py = r.y() + int(row * sy)
            pen2 = QPen(self._stage_color, 1, Qt.PenStyle.DotLine)
            p.setPen(pen2)
            p.drawRect(px, py, cell_w, cell_h)

        # label de step ABAIXO da imagem
        if self._label:
            label_y = r.bottom() + 6
            p.setPen(QColor("#6c7086"))
            p.setFont(QFont("sans-serif", 11))
            p.drawText(
                0, label_y, self.width(), 22,
                Qt.AlignmentFlag.AlignCenter,
                self._label,
            )

        p.end()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._reposition()
        self.update()

    def _reposition(self):
        # botão "Abrir imagem" centralizado
        self._btn_open.move(
            (self.width()  - self._btn_open.width())  // 2,
            (self.height() - self._btn_open.height()) // 2,
        )
        # botão toggle canto superior direito
        self._btn_toggle.move(
            self.width() - self._btn_toggle.width() - 10,
            10,
        )
