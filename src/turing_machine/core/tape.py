from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple


@dataclass
class Tape:
    blank_symbol: str

    def __post_init__(self) -> None:
        self._cells: Dict[int, str] = {}

    def load(self, data: Iterable[str], head: int = 0) -> None:
        self._cells.clear()
        for idx, symbol in enumerate(data):
            if symbol != self.blank_symbol:
                self._cells[idx] = symbol
        if head not in self._cells:
            self._cells.setdefault(head, self.blank_symbol)

    def read(self, position: int) -> str:
        return self._cells.get(position, self.blank_symbol)

    def write(self, position: int, symbol: str) -> None:
        if symbol == self.blank_symbol:
            self._cells.pop(position, None)
            return
        self._cells[position] = symbol

    def snapshot(self, start: int, end: int) -> List[Tuple[int, str]]:
        return [(pos, self.read(pos)) for pos in range(start, end + 1)]

    def non_blank_range(self) -> Tuple[int, int]:
        if not self._cells:
            return (0, 0)
        keys = sorted(self._cells.keys())
        return (keys[0], keys[-1])
