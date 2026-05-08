from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Optional

from .models import MachineDefinition, RuntimeLimits, StepResult
from .tape import Tape


@dataclass
class ExecutorSnapshot:
    step_count: int
    current_state: str
    head_position: int
    halted: bool
    halt_reason: Optional[str]


class TuringExecutor:
    def __init__(self, machine: MachineDefinition, limits: RuntimeLimits | None = None) -> None:
        self.machine = machine
        self.machine.validate()
        self.limits = limits or RuntimeLimits()
        self.tape = Tape(machine.blank_symbol)
        self.reset()

    def reset(self) -> None:
        self.tape.load(self.machine.initial_tape, self.machine.initial_head)
        self.current_state = self.machine.start_state
        self.head_position = self.machine.initial_head
        self.step_count = 0
        self.halted = False
        self.halt_reason: Optional[str] = None
        self._start_time = time.perf_counter()

    def snapshot(self) -> ExecutorSnapshot:
        return ExecutorSnapshot(
            step_count=self.step_count,
            current_state=self.current_state,
            head_position=self.head_position,
            halted=self.halted,
            halt_reason=self.halt_reason,
        )

    def _check_limits(self) -> Optional[str]:
        if self.step_count >= self.limits.max_steps:
            return "达到最大步数限制"
        elapsed = time.perf_counter() - self._start_time
        if elapsed >= self.limits.max_runtime_seconds:
            return "达到最大运行时长限制"
        return None

    def step(self) -> StepResult:
        if self.halted:
            return StepResult(
                step_index=self.step_count,
                state=self.current_state,
                head_position=self.head_position,
                read_symbol=self.tape.read(self.head_position),
                write_symbol=None,
                move_direction=None,
                next_state=None,
                halted=True,
                halt_reason=self.halt_reason,
            )

        if self.current_state in self.machine.halt_states:
            self.halted = True
            self.halt_reason = "进入停机状态"
            return self.step()

        limit_reason = self._check_limits()
        if limit_reason:
            self.halted = True
            self.halt_reason = limit_reason
            return self.step()

        read_symbol = self.tape.read(self.head_position)
        key = (self.current_state, read_symbol)
        if key not in self.machine.transitions:
            self.halted = True
            self.halt_reason = "未找到可用转移规则"
            return self.step()

        next_state, write_symbol, direction = self.machine.transitions[key]
        self.tape.write(self.head_position, write_symbol)
        if direction == "L":
            self.head_position -= 1
        elif direction == "R":
            self.head_position += 1

        previous_state = self.current_state
        self.current_state = next_state
        self.step_count += 1
        halted = self.current_state in self.machine.halt_states
        if halted:
            self.halted = True
            self.halt_reason = "进入停机状态"

        return StepResult(
            step_index=self.step_count,
            state=previous_state,
            head_position=self.head_position,
            read_symbol=read_symbol,
            write_symbol=write_symbol,
            move_direction=direction,
            next_state=next_state,
            halted=self.halted,
            halt_reason=self.halt_reason,
        )

    def run_until_pause_or_halt(
        self,
        on_step: Callable[[StepResult], None],
        stop_check: Callable[[], bool],
    ) -> None:
        while not self.halted and not stop_check():
            result = self.step()
            on_step(result)
