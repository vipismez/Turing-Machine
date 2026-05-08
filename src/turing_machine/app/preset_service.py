from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from turing_machine.core.models import MachineDefinition, symbols_from_iterable


@dataclass(slots=True)
class PresetSummary:
    name: str
    description: str
    state_count: int
    source: str
    file_name: str


class PresetService:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.builtin_dir = base_dir / "presets"
        self.user_dir = base_dir / "user_presets"
        self.user_dir.mkdir(exist_ok=True)

    def list_presets(self) -> List[PresetSummary]:
        items: List[PresetSummary] = []
        for directory, source in ((self.builtin_dir, "builtin"), (self.user_dir, "user")):
            if not directory.exists():
                continue
            for file in sorted(directory.glob("*.json")):
                try:
                    raw = json.loads(file.read_text(encoding="utf-8"))
                    items.append(
                        PresetSummary(
                            name=raw.get("name", file.stem),
                            description=raw.get("description", ""),
                            state_count=int(raw.get("state_count", 0)),
                            source=source,
                            file_name=file.name,
                        )
                    )
                except Exception:
                    continue
        return items

    def filter_by_state_count(self, state_count: int) -> List[PresetSummary]:
        return [item for item in self.list_presets() if item.state_count == state_count]

    def load_preset(self, source: str, file_name: str) -> MachineDefinition:
        directory = self.builtin_dir if source == "builtin" else self.user_dir
        file_path = directory / file_name
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        return self._from_raw(raw)

    def export_definition(self, machine: MachineDefinition, target: Path) -> None:
        raw = {
            "name": machine.name,
            "description": machine.description,
            "state_count": machine.state_count,
            "states": sorted(machine.states),
            "alphabet": sorted(machine.alphabet),
            "blank_symbol": machine.blank_symbol,
            "start_state": machine.start_state,
            "halt_states": sorted(machine.halt_states),
            "initial_tape": machine.initial_tape,
            "initial_head": machine.initial_head,
            "transitions": [
                {
                    "state": state,
                    "read": read,
                    "next_state": next_state,
                    "write": write,
                    "move": move,
                }
                for (state, read), (next_state, write, move) in sorted(machine.transitions.items())
            ],
        }
        target.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")

    def import_preset(self, source_file: Path) -> Tuple[str, PresetSummary]:
        raw = json.loads(source_file.read_text(encoding="utf-8"))
        machine = self._from_raw(raw)
        safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in machine.name).strip("_")
        if not safe_name:
            safe_name = "imported_preset"
        target_name = f"{safe_name}.json"
        target = self.user_dir / target_name
        index = 1
        while target.exists():
            target = self.user_dir / f"{safe_name}_{index}.json"
            index += 1
        self.export_definition(machine, target)
        summary = PresetSummary(
            name=machine.name,
            description=machine.description,
            state_count=machine.state_count,
            source="user",
            file_name=target.name,
        )
        return str(target), summary

    def create_blank_machine(self, state_count: int) -> MachineDefinition:
        states = {f"q{i}" for i in range(state_count)}
        if "q_halt" not in states:
            states.add("q_halt")
        alphabet = {"0", "1", "_"}
        return MachineDefinition(
            name=f"Blank_{state_count}_states",
            description="二进制空白模板，可自行编辑转移规则",
            state_count=state_count,
            states=states,
            alphabet={"0", "1"},
            blank_symbol="0",
            start_state="q0",
            halt_states={"q_halt"},
            transitions={},
            initial_tape=["0", "1", "0", "1"],
            initial_head=0,
        )

    def _from_raw(self, raw: Dict) -> MachineDefinition:
        transitions = {}
        for item in raw.get("transitions", []):
            key = (item["state"], item["read"])
            value = (item["next_state"], item["write"], item["move"])
            transitions[key] = value
        machine = MachineDefinition(
            name=raw["name"],
            description=raw.get("description", ""),
            state_count=int(raw.get("state_count", 2)),
            states=set(raw["states"]),
            alphabet=symbols_from_iterable(raw["alphabet"]),
            blank_symbol=raw.get("blank_symbol", "_"),
            start_state=raw["start_state"],
            halt_states=set(raw["halt_states"]),
            transitions=transitions,
            initial_tape=list(raw.get("initial_tape", [])),
            initial_head=int(raw.get("initial_head", 0)),
        )
        machine.validate()
        return machine
