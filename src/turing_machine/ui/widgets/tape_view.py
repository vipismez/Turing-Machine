from __future__ import annotations

from typing import List, Tuple

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget


class TapeView(QWidget):
    MODE_INFINITE = "infinite"
    MODE_FIXED = "fixed"

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(140)
        self.mode = self.MODE_INFINITE
        self.window_cells = 21
        self.head_position = 0
        self.cells: List[Tuple[int, str]] = []
        self.blank_symbol = "0"

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.update()

    def set_snapshot(self, cells: List[Tuple[int, str]], head_position: int, blank_symbol: str) -> None:
        self.cells = cells
        self.head_position = head_position
        self.blank_symbol = blank_symbol
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.fillRect(self.rect(), QColor("#f4f1ea"))

        width = self.width()
        height = self.height()
        cell_w = max(28, width // self.window_cells)
        y = height // 2 - 26

        if self.mode == self.MODE_INFINITE:
            start = self.head_position - self.window_cells // 2
        else:
            start = max(0, self.head_position - self.window_cells // 2)

        visible = {pos: symbol for pos, symbol in self.cells}

        font = QFont("Consolas", 10)
        painter.setFont(font)
        for i in range(self.window_cells):
            pos = start + i
            rect_x = i * cell_w
            rect_w = cell_w - 2
            symbol = visible.get(pos, self.blank_symbol)

            is_head = pos == self.head_position
            painter.setPen(QPen(QColor("#3d3a35"), 1))
            painter.setBrush(QColor("#ffe0a3") if is_head else QColor("#fffaf2"))
            painter.drawRect(rect_x, y, rect_w, 52)
            painter.drawText(rect_x, y, rect_w, 52, Qt.AlignCenter, symbol)

            painter.setPen(QPen(QColor("#7a7367"), 1))
            painter.drawText(rect_x, y + 56, rect_w, 20, Qt.AlignCenter, str(pos))

        painter.setPen(QPen(QColor("#b0413e"), 2))
        head_x = (self.window_cells // 2) * cell_w + cell_w // 2 if self.mode == self.MODE_INFINITE else (self.head_position - start) * cell_w + cell_w // 2
        painter.drawLine(head_x, y - 18, head_x, y - 2)
        painter.drawText(head_x - 18, y - 38, 36, 20, Qt.AlignCenter, "HEAD")
