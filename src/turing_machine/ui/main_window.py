from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QComboBox,
    QSlider,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from turing_machine.app.preset_service import PresetService, PresetSummary
from turing_machine.core.executor import TuringExecutor
from turing_machine.core.models import MachineDefinition, RuntimeLimits
from turing_machine.ui.widgets.graph_view import GraphView
from turing_machine.ui.widgets.rule_editor import RuleEditor
from turing_machine.ui.widgets.tape_view import TapeView


class MainWindow(QMainWindow):
    def __init__(self, base_dir: Path) -> None:
        super().__init__()
        self.base_dir = base_dir
        self.setWindowTitle("Turing Machine Studio")
        self.resize(1400, 900)
        self.setWindowState(self.windowState() | Qt.WindowMaximized)

        self.preset_service = PresetService(base_dir)

        self.current_machine: Optional[MachineDefinition] = None
        self.executor: Optional[TuringExecutor] = None
        self.recent_edge: Optional[tuple[str, str]] = None

        self.run_timer = QTimer(self)
        self.run_timer.timeout.connect(self._run_tick)

        self._build_ui()
        self._apply_styles()
        self._bind_events()
        self._refresh_preset_list()

    def _build_ui(self) -> None:
        root = QWidget(self)
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        workspace_splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(workspace_splitter, 1)

        preset_group = QGroupBox("预设与机器")
        preset_layout = QGridLayout(preset_group)
        self.state_filter_combo = QComboBox()
        self.state_filter_combo.addItems([str(i) for i in range(2, 7)])
        self.preset_combo = QComboBox()
        self.load_preset_btn = QPushButton("加载预设")
        self.new_blank_btn = QPushButton("新建空白机")
        self.import_btn = QPushButton("导入预设")
        self.export_btn = QPushButton("导出当前机")

        preset_layout.addWidget(QLabel("状态数筛选"), 0, 0)
        preset_layout.addWidget(self.state_filter_combo, 0, 1)
        preset_layout.addWidget(QLabel("预设"), 1, 0)
        preset_layout.addWidget(self.preset_combo, 1, 1, 1, 3)
        preset_layout.addWidget(self.load_preset_btn, 2, 0)
        preset_layout.addWidget(self.new_blank_btn, 2, 1)
        preset_layout.addWidget(self.import_btn, 2, 2)
        preset_layout.addWidget(self.export_btn, 2, 3)

        control_group = QGroupBox("控制和规则")
        control_layout = QGridLayout(control_group)
        self.start_btn = QPushButton("开始")
        self.pause_btn = QPushButton("暂停/继续")
        self.step_btn = QPushButton("单步")
        self.stop_btn = QPushButton("结束")
        self.add_rule_btn = QPushButton("新增规则行")
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("无限滚动", TapeView.MODE_INFINITE)
        self.mode_combo.addItem("固定网格", TapeView.MODE_FIXED)
        self.speed_slider = QSlider()
        self.speed_slider.setOrientation(Qt.Horizontal)
        self.speed_slider.setMinimum(1)
        self.speed_slider.setMaximum(30)
        self.speed_slider.setValue(8)

        control_layout.addWidget(self.start_btn, 0, 0)
        control_layout.addWidget(self.pause_btn, 0, 1)
        control_layout.addWidget(self.step_btn, 0, 2)
        control_layout.addWidget(self.stop_btn, 0, 3)
        control_layout.addWidget(self.add_rule_btn, 0, 4)
        control_layout.addWidget(QLabel("纸带模式"), 1, 0)
        control_layout.addWidget(self.mode_combo, 1, 1)
        control_layout.addWidget(QLabel("运行速度"), 1, 2)
        control_layout.addWidget(self.speed_slider, 1, 3, 1, 2)

        self.rule_editor = RuleEditor()
        control_layout.addWidget(self.rule_editor, 2, 0, 1, 5)

        self.tape_view = TapeView()

        tape_group = QGroupBox("纸带视图")
        tape_layout = QVBoxLayout(tape_group)
        tape_layout.addWidget(self.tape_view)

        self.graph_view = GraphView()
        graph_group = QGroupBox("状态转移图")
        graph_layout = QVBoxLayout(graph_group)
        graph_layout.addWidget(self.graph_view)

        bottom_group = QGroupBox("运行信息")
        bottom_layout = QGridLayout(bottom_group)

        self.info_label = QLabel("尚未加载机器")
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        bottom_group.setMaximumHeight(190)

        bottom_layout.addWidget(self.info_label, 0, 0, 1, 4)
        bottom_layout.addWidget(self.log_text, 1, 0, 1, 4)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.addWidget(preset_group)
        left_layout.addWidget(control_group)
        left_layout.addWidget(bottom_group)

        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        center_layout.addWidget(tape_group)
        center_layout.addWidget(graph_group, 1)

        workspace_splitter.addWidget(left_panel)
        workspace_splitter.addWidget(center_panel)
        workspace_splitter.setStretchFactor(0, 3)
        workspace_splitter.setStretchFactor(1, 7)
        workspace_splitter.setSizes([460, 1120])

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow {
                background: #f7f3ea;
            }
            QLabel {
                color: #2f2a25;
            }
            QGroupBox {
                border: 1px solid #d8cfbf;
                border-radius: 10px;
                margin-top: 14px;
                padding-top: 10px;
                background: #fffaf1;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 2px 6px;
                color: #504337;
            }
            QPushButton {
                min-height: 30px;
                border: 1px solid #c7b79d;
                border-radius: 8px;
                background: #f0e4d1;
                color: #3f3328;
                padding: 4px 8px;
            }
            QPushButton:hover {
                background: #ead9bc;
            }
            QPushButton:pressed {
                background: #dfcaa6;
            }
            QComboBox, QSlider, QTextEdit {
                border: 1px solid #d7ccb9;
                border-radius: 6px;
                background: #fffdf8;
                color: #2f2a25;
                padding: 4px;
            }
            QTextEdit {
                font-family: Consolas;
                font-size: 12px;
            }
            """
        )

    def _bind_events(self) -> None:
        self.state_filter_combo.currentTextChanged.connect(self._refresh_preset_list)
        self.load_preset_btn.clicked.connect(self._load_selected_preset)
        self.new_blank_btn.clicked.connect(self._create_blank_machine)
        self.import_btn.clicked.connect(self._import_preset)
        self.export_btn.clicked.connect(self._export_machine)

        self.start_btn.clicked.connect(self._start_run)
        self.pause_btn.clicked.connect(self._toggle_pause)
        self.step_btn.clicked.connect(self._single_step)
        self.stop_btn.clicked.connect(self._stop_run)
        self.mode_combo.currentIndexChanged.connect(self._change_tape_mode)
        self.add_rule_btn.clicked.connect(self.rule_editor.append_empty_row)

    def _refresh_preset_list(self, *_args) -> None:
        self.preset_combo.clear()
        target = int(self.state_filter_combo.currentText())
        summaries = self.preset_service.filter_by_state_count(target)
        for item in summaries:
            text = f"[{item.source}] {item.name} - {item.description}"
            self.preset_combo.addItem(text, item)

    def _load_selected_preset(self) -> None:
        summary = self.preset_combo.currentData()
        if not isinstance(summary, PresetSummary):
            return
        try:
            machine = self.preset_service.load_preset(summary.source, summary.file_name)
            self._apply_machine(machine)
            self._log(f"已加载预设: {machine.name}")
        except Exception as exc:
            QMessageBox.critical(self, "加载失败", str(exc))

    def _create_blank_machine(self) -> None:
        count = int(self.state_filter_combo.currentText())
        machine = self.preset_service.create_blank_machine(count)
        self._apply_machine(machine)
        self._log(f"已创建空白机: {machine.name}")

    def _machine_from_editor(self) -> MachineDefinition:
        if not self.current_machine:
            raise ValueError("请先加载预设或新建空白机")
        transitions = self.rule_editor.to_transitions()
        machine = MachineDefinition(
            name=self.current_machine.name,
            description=self.current_machine.description,
            state_count=self.current_machine.state_count,
            states=set(self.current_machine.states),
            alphabet=set(self.current_machine.alphabet),
            blank_symbol=self.current_machine.blank_symbol,
            start_state=self.current_machine.start_state,
            halt_states=set(self.current_machine.halt_states),
            transitions=transitions,
            initial_tape=list(self.current_machine.initial_tape),
            initial_head=self.current_machine.initial_head,
        )
        machine.validate()
        return machine

    def _apply_machine(self, machine: MachineDefinition) -> None:
        self.current_machine = machine
        self.executor = TuringExecutor(machine, RuntimeLimits(max_steps=10_000_000, max_runtime_seconds=600.0))
        self.rule_editor.set_choices(list(machine.states), list(machine.alphabet))
        self.rule_editor.load_transitions(machine.transitions)
        self.graph_view.load_machine(machine.states, machine.transitions, current_state=machine.start_state, recent_edge=None)
        self._refresh_runtime_panel()
        self._refresh_tape()

    def _change_tape_mode(self, *_args) -> None:
        mode = self.mode_combo.currentData()
        self.tape_view.set_mode(mode)

    def _start_run(self) -> None:
        try:
            machine = self._machine_from_editor()
            self._apply_machine(machine)
            self.run_timer.start(self._speed_to_interval())
            self._log("开始连续运行")
        except Exception as exc:
            QMessageBox.warning(self, "启动失败", str(exc))

    def _toggle_pause(self) -> None:
        if self.run_timer.isActive():
            self.run_timer.stop()
            self._log("已暂停")
            return
        if self.executor and not self.executor.halted:
            self.run_timer.start(self._speed_to_interval())
            self._log("继续运行")

    def _single_step(self) -> None:
        try:
            if not self.executor:
                machine = self._machine_from_editor()
                self._apply_machine(machine)
            self._run_one_step()
        except Exception as exc:
            QMessageBox.warning(self, "单步失败", str(exc))

    def _stop_run(self) -> None:
        self.run_timer.stop()
        if self.executor:
            self.executor.reset()
            self.recent_edge = None
            self._refresh_runtime_panel()
            self._refresh_tape()
            if self.current_machine:
                self.graph_view.load_machine(self.current_machine.states, self.current_machine.transitions, current_state=self.executor.current_state, recent_edge=None)
        self._log("已结束并重置")

    def _run_tick(self) -> None:
        self._run_one_step()

    def _run_one_step(self) -> None:
        if not self.executor:
            return
        result = self.executor.step()
        if result.next_state:
            self.recent_edge = (result.state, result.next_state)
        self._refresh_runtime_panel(result_text=result)
        self._refresh_tape()
        if self.current_machine:
            self.graph_view.highlight(self.executor.current_state, self.recent_edge)
        if result.halted:
            self.run_timer.stop()
            self._log(f"运行结束: {result.halt_reason}")

    def _refresh_runtime_panel(self, result_text=None) -> None:
        if not self.executor:
            self.info_label.setText("尚未加载机器")
            return
        snap = self.executor.snapshot()
        text = (
            f"状态: {snap.current_state} | 步数: {snap.step_count} | 头位置: {snap.head_position} | "
            f"停止: {'是' if snap.halted else '否'}"
        )
        if snap.halt_reason:
            text += f" | 原因: {snap.halt_reason}"
        self.info_label.setText(text)
        if result_text and result_text.next_state:
            self._log(
                f"step={result_text.step_index} {result_text.state} --[{result_text.read_symbol}/{result_text.write_symbol}, {result_text.move_direction}]--> {result_text.next_state}"
            )

    def _refresh_tape(self) -> None:
        if not self.executor:
            return
        left = self.executor.head_position - 40
        right = self.executor.head_position + 40
        snapshot = self.executor.tape.snapshot(left, right)
        self.tape_view.set_snapshot(snapshot, self.executor.head_position, self.executor.machine.blank_symbol)

    def _speed_to_interval(self) -> int:
        speed = self.speed_slider.value()
        return max(10, int(1000 / speed))

    def _import_preset(self) -> None:
        file_name, _ = QFileDialog.getOpenFileName(self, "导入预设", str(self.base_dir), "JSON (*.json)")
        if not file_name:
            return
        try:
            target, summary = self.preset_service.import_preset(Path(file_name))
            self._refresh_preset_list()
            self._log(f"已导入预设: {summary.name} -> {target}")
        except Exception as exc:
            QMessageBox.warning(self, "导入失败", str(exc))

    def _export_machine(self) -> None:
        if not self.current_machine:
            QMessageBox.information(self, "提示", "请先加载机器")
            return
        file_name, _ = QFileDialog.getSaveFileName(self, "导出机器", str(self.base_dir / f"{self.current_machine.name}.json"), "JSON (*.json)")
        if not file_name:
            return
        try:
            machine = self._machine_from_editor()
            self.preset_service.export_definition(machine, Path(file_name))
            self._log(f"已导出到: {file_name}")
        except Exception as exc:
            QMessageBox.warning(self, "导出失败", str(exc))

    def _log(self, message: str) -> None:
        self.log_text.append(message)
