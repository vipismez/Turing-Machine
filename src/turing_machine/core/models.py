from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Set, Tuple


MoveDirection = str
TransitionKey = Tuple[str, str]
TransitionValue = Tuple[str, str, MoveDirection]


@dataclass(slots=True)
class MachineDefinition:
    """Deterministic single-tape Turing machine definition for the simulator.

    Note: This project intentionally constrains the tape alphabet to binary {0, 1}.
    """

    name: str
    description: str
    state_count: int
    states: Set[str]
    alphabet: Set[str]
    blank_symbol: str
    start_state: str
    halt_states: Set[str]
    transitions: Dict[TransitionKey, TransitionValue]
    initial_tape: List[str] = field(default_factory=list)
    initial_head: int = 0

    def validate(self) -> None:
        """Validate structural correctness and project-specific constraints."""
        if self.blank_symbol == "":
            raise ValueError("blank_symbol 不能为空")
        if self.alphabet != {"0", "1"}:
            raise ValueError("纸带符号只能是 0 和 1")
        if self.blank_symbol != "0":
            raise ValueError("空白符固定为 0")
        if self.start_state not in self.states:
            raise ValueError("start_state 不在 states 中")
        if not self.halt_states.issubset(self.states):
            raise ValueError("halt_states 必须是 states 的子集")
        for (state, symbol), (next_state, write_symbol, direction) in self.transitions.items():
            if state not in self.states:
                raise ValueError(f"transition 状态无效: {state}")
            if next_state not in self.states:
                raise ValueError(f"transition next_state 无效: {next_state}")
            if symbol not in self.alphabet:
                raise ValueError(f"transition 读取符号无效: {symbol}")
            if write_symbol not in self.alphabet:
                raise ValueError(f"transition 写入符号无效: {write_symbol}")
            if direction not in {"L", "R", "N"}:
                raise ValueError(f"移动方向无效: {direction}")


@dataclass(slots=True)
class StepResult:
    """Single execution step snapshot used by UI and logs."""

    step_index: int
    state: str
    head_position: int
    read_symbol: str
    write_symbol: Optional[str]
    move_direction: Optional[str]
    next_state: Optional[str]
    halted: bool
    halt_reason: Optional[str]


@dataclass(slots=True)
class RuntimeLimits:
    """Runtime guards to prevent accidental infinite execution in UI mode."""

    max_steps: int = 10_000_000
    max_runtime_seconds: float = 600.0


def symbols_from_iterable(items: Iterable[str]) -> Set[str]:
    """Normalize symbol collection by dropping empty strings."""

    return {item for item in items if item != ""}
