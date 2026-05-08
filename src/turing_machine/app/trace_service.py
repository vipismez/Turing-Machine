from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from turing_machine.core.models import StepResult


@dataclass(slots=True)
class TraceFrame:
    step_index: int
    state: str
    head_position: int
    read_symbol: str
    write_symbol: Optional[str]
    move_direction: Optional[str]
    next_state: Optional[str]
    halted: bool
    halt_reason: Optional[str]


class TraceService:
    def __init__(self) -> None:
        self._frames: List[TraceFrame] = []
        self._cursor: int = -1
        self.recording_enabled = True

    def clear(self) -> None:
        self._frames.clear()
        self._cursor = -1

    def push(self, result: StepResult) -> None:
        if not self.recording_enabled:
            return
        frame = TraceFrame(
            step_index=result.step_index,
            state=result.state,
            head_position=result.head_position,
            read_symbol=result.read_symbol,
            write_symbol=result.write_symbol,
            move_direction=result.move_direction,
            next_state=result.next_state,
            halted=result.halted,
            halt_reason=result.halt_reason,
        )
        self._frames.append(frame)
        self._cursor = len(self._frames) - 1

    def all_frames(self) -> List[TraceFrame]:
        return list(self._frames)

    def has_frames(self) -> bool:
        return len(self._frames) > 0

    def reset_cursor(self) -> None:
        self._cursor = 0 if self._frames else -1

    def current(self) -> Optional[TraceFrame]:
        if self._cursor < 0 or self._cursor >= len(self._frames):
            return None
        return self._frames[self._cursor]

    def next(self) -> Optional[TraceFrame]:
        if not self._frames:
            return None
        self._cursor = min(self._cursor + 1, len(self._frames) - 1)
        return self.current()

    def prev(self) -> Optional[TraceFrame]:
        if not self._frames:
            return None
        self._cursor = max(self._cursor - 1, 0)
        return self.current()
