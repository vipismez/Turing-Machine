from turing_machine.core.executor import TuringExecutor
from turing_machine.core.models import MachineDefinition, RuntimeLimits


def _sample_machine() -> MachineDefinition:
    return MachineDefinition(
        name="sample",
        description="",
        state_count=2,
        states={"q0", "q1", "q_halt"},
        alphabet={"0", "1"},
        blank_symbol="0",
        start_state="q0",
        halt_states={"q_halt"},
        transitions={
            ("q0", "1"): ("q1", "1", "R"),
            ("q1", "1"): ("q0", "1", "R"),
            ("q0", "0"): ("q_halt", "0", "N"),
            ("q1", "0"): ("q_halt", "0", "N"),
        },
        initial_tape=["1", "1", "0"],
        initial_head=0,
    )


def test_executor_halts() -> None:
    executor = TuringExecutor(_sample_machine(), RuntimeLimits(max_steps=100, max_runtime_seconds=3.0))
    while not executor.halted:
        executor.step()
    snap = executor.snapshot()
    assert snap.halted
    assert snap.halt_reason in {"进入停机状态", "未找到可用转移规则"}
