from __future__ import annotations

from typing import Dict, List, Tuple

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QHeaderView, QTableWidget, QTableWidgetItem

from turing_machine.core.models import TransitionKey, TransitionValue


class RuleEditor(QTableWidget):
    HEADERS = ["状态", "读取", "下一状态", "写入", "移动(L/R/N)"]

    def __init__(self, parent=None) -> None:
        super().__init__(0, len(self.HEADERS), parent)
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setSortingEnabled(False)
        self._states: List[str] = []
        self._symbols: List[str] = []
        self._moves: List[str] = ["L", "R", "N"]

    def set_choices(self, states: List[str], symbols: List[str]) -> None:
        self._states = sorted(states)
        self._symbols = sorted(symbols)

    def load_transitions(self, transitions: Dict[TransitionKey, TransitionValue]) -> None:
        self.setRowCount(0)
        for (state, read), (next_state, write, move) in sorted(transitions.items()):
            self._append_row_with_values(state, read, next_state, write, move)

    def to_transitions(self) -> Dict[TransitionKey, TransitionValue]:
        result: Dict[Tuple[str, str], Tuple[str, str, str]] = {}
        for row in range(self.rowCount()):
            values = [self._cell_text(row, col) for col in range(self.columnCount())]
            state, read, next_state, write, move = values
            if not all(values):
                continue
            result[(state, read)] = (next_state, write, move.upper())
        return result

    def append_empty_row(self) -> None:
        default_state = self._states[0] if self._states else ""
        default_symbol = self._symbols[0] if self._symbols else ""
        self._append_row_with_values(default_state, default_symbol, default_state, default_symbol, "N")

    def _append_row_with_values(self, state: str, read: str, next_state: str, write: str, move: str) -> None:
        row = self.rowCount()
        self.insertRow(row)
        self._set_combo(row, 0, self._states, state)
        self._set_combo(row, 1, self._symbols, read)
        self._set_combo(row, 2, self._states, next_state)
        self._set_combo(row, 3, self._symbols, write)
        self._set_combo(row, 4, self._moves, move)

    def _set_combo(self, row: int, col: int, options: List[str], value: str) -> None:
        if not options:
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignCenter)
            self.setItem(row, col, item)
            return
        combo = QComboBox(self)
        combo.addItems(options)
        idx = combo.findText(value)
        combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.setCellWidget(row, col, combo)

    def _cell_text(self, row: int, col: int) -> str:
        widget = self.cellWidget(row, col)
        if isinstance(widget, QComboBox):
            return widget.currentText().strip()
        item = self.item(row, col)
        return item.text().strip() if item else ""
