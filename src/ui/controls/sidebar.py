import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QButtonGroup, QComboBox, QFrame, QSizePolicy,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QFont, QPen, QBrush


ALGOS = [
    "Erosion", "Dilation", "Opening", "Closing",
    "Thinning", "Skeleton", "Pruning", "Convex Hull",
]
SE_TYPES = ["Square", "Cross", "Ellipse"]
SE_SIZES = [3, 5, 7, 9]


class _SEGrid(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(110)
        self._se: np.ndarray | None = None

    def set_se(self, se: np.ndarray | None) -> None:
        self._se = se
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#181825"))
        if self._se is None:
            p.end()
            return

        arr = self._se.astype(np.int8)
        rows, cols = arr.shape
        gap = 4
        cell = min(
            (self.width()  - gap) // max(cols, 1) - gap,
            (self.height() - gap) // max(rows, 1) - gap,
            40,
        )
        cell = max(cell, 16)

        total_w = cols * (cell + gap) - gap
        total_h = rows * (cell + gap) - gap
        ox = (self.width()  - total_w) // 2
        oy = (self.height() - total_h) // 2

        font = QFont("monospace", max(cell // 3, 8), QFont.Weight.Bold)
        p.setFont(font)

        for r in range(rows):
            for c in range(cols):
                x = ox + c * (cell + gap)
                y = oy + r * (cell + gap)
                v = int(arr[r, c])
                if v == 1:
                    bg, bd, tx, tc = "#1e4620", "#a6e3a1", "1", "#a6e3a1"
                elif v == 0:
                    bg, bd, tx, tc = "#4a1020", "#f38ba8", "0", "#f38ba8"
                else:
                    bg, bd, tx, tc = "#252535", "#45475a", "·", "#585b70"
                p.fillRect(x, y, cell, cell, QBrush(QColor(bg)))
                p.setPen(QPen(QColor(bd), 1))
                p.drawRect(x, y, cell, cell)
                p.setPen(QPen(QColor(tc)))
                p.drawText(x, y, cell, cell, Qt.AlignmentFlag.AlignCenter, tx)
        p.end()


class Sidebar(QWidget):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setFixedWidth(240)
        self.setStyleSheet("background-color: #1e1e2e;")

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 16, 12, 16)
        root.setSpacing(6)

        # título
        title = QLabel("Morphological\nOperations")
        title.setStyleSheet("color:#cdd6f4; font-size:14px; font-weight:700; line-height:1.4;")
        root.addWidget(title)
        root.addSpacing(8)

        # botões de algoritmo
        self._grp = QButtonGroup(self)
        self._grp.setExclusive(True)
        self._btns: dict[str, QPushButton] = {}
        for algo in ALGOS:
            btn = QPushButton(algo)
            btn.setCheckable(True)
            btn.setFixedHeight(34)
            btn.setStyleSheet(_ALGO_STYLE)
            self._grp.addButton(btn)
            self._btns[algo] = btn
            root.addWidget(btn)
        self._btns["Erosion"].setChecked(True)

        root.addSpacing(10)
        root.addWidget(_sep())
        root.addSpacing(8)

        # Struct Element
        se_lbl = QLabel("Struct Element")
        se_lbl.setStyleSheet("color:#6c7086; font-size:11px; font-weight:600;")
        root.addWidget(se_lbl)

        self._grid = _SEGrid()
        root.addWidget(self._grid)

        # legenda
        leg = QLabel(
            "<span style='color:#a6e3a1'>■</span> objeto &nbsp;"
            "<span style='color:#f38ba8'>■</span> fundo &nbsp;"
            "<span style='color:#585b70'>■</span> don't care"
        )
        leg.setTextFormat(Qt.TextFormat.RichText)
        leg.setStyleSheet("font-size:10px; color:#585b70;")
        leg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(leg)

        root.addSpacing(6)

        # tipo
        type_lbl = QLabel("Tipo")
        type_lbl.setStyleSheet("color:#6c7086; font-size:10px;")
        root.addWidget(type_lbl)
        self.se_type = QComboBox()
        self.se_type.addItems(SE_TYPES)
        self.se_type.setStyleSheet(_COMBO_STYLE)
        self.se_type.setFixedHeight(30)
        root.addWidget(self.se_type)

        # tamanho
        size_lbl = QLabel("Tamanho")
        size_lbl.setStyleSheet("color:#6c7086; font-size:10px;")
        root.addWidget(size_lbl)
        self.se_size = QComboBox()
        self.se_size.addItems([f"{s}×{s}" for s in SE_SIZES])
        self.se_size.setStyleSheet(_COMBO_STYLE)
        self.se_size.setFixedHeight(30)
        root.addWidget(self.se_size)

        root.addStretch()
        root.addWidget(_sep())
        root.addSpacing(6)

        self.btn_open = QPushButton("Abrir Imagem")
        self.btn_open.setFixedHeight(34)
        self.btn_open.setStyleSheet(_OPEN_STYLE)
        root.addWidget(self.btn_open)
        self.btn_open.clicked.connect(lambda: self.controller.request_image_dialog(self))

    def selected_algo(self) -> str:
        for name, btn in self._btns.items():
            if btn.isChecked():
                return name
        return "Erosion"

    def selected_se_type(self) -> str:
        return self.se_type.currentText()

    def selected_se_size(self) -> int:
        return SE_SIZES[self.se_size.currentIndex()]

    def update_se_preview(self, se: np.ndarray | None) -> None:
        self._grid.set_se(se)


_ALGO_STYLE = """
QPushButton {
    background-color: transparent;
    color: #a6adc8;
    border: 1px solid #313244;
    border-radius: 6px;
    padding: 0 12px;
    text-align: left;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #262637;
    color: #cdd6f4;
    border-color: #45475a;
}
QPushButton:checked {
    background-color: #1a2f4a;
    color: #89b4fa;
    border-color: #89b4fa;
    font-weight: 600;
}
"""

_COMBO_STYLE = """
QComboBox {
    background-color: #181825;
    color: #cdd6f4;
    border: 1px solid #313244;
    border-radius: 5px;
    padding: 2px 8px;
    font-size: 12px;
}
QComboBox:hover { border-color: #45475a; }
QComboBox QAbstractItemView {
    background-color: #313244;
    color: #cdd6f4;
    selection-background-color: #89b4fa;
    selection-color: #1e1e2e;
}
"""

_OPEN_STYLE = """
QPushButton {
    background-color: #262637;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    font-size: 13px;
}
QPushButton:hover { background-color:#313244; border-color:#89b4fa; color:#89b4fa; }
QPushButton:pressed { background-color:#89b4fa; color:#1e1e2e; }
"""


def _sep() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setStyleSheet("color:#313244; max-height:1px;")
    return f
