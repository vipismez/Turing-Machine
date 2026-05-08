# Turing Machine Studio

一个基于 PySide6 的 Windows 桌面图灵机可视化程序（单带确定型图灵机）。

## 当前特性

- 纸带符号固定为二进制：仅 `0` 和 `1`（`0` 为默认空白位）
- 状态数筛选：支持 2/3/4/5/6 状态预设
- 规则编辑：表格下拉选择（状态/读写符号/移动方向），减少输入错误
- 运行控制：开始、暂停/继续、单步、结束
- 双视图可视化：纸带视图 + 状态转移图
- 预设管理：加载、导入、导出（JSON）
- 运行保护：默认 `max_steps=10,000,000`、`max_runtime_seconds=600`
- 窗口行为：程序启动默认最大化

## 内置高价值预设（2符号）

- 2状态：Busy Beaver Champion、Infinite Sweeper（非停机演示）
- 3状态：Busy Beaver Champion、Unary Increment（教学机）
- 4状态：Busy Beaver Champion、Bit Inverter（教学机）
- 5状态：Busy Beaver Champion、Binary Pattern Writer、Non-Halting Cycle

## 快速开始

1. 安装依赖

```powershell
pip install -r requirements.txt
```

2. 启动程序

```powershell
$env:PYTHONPATH = "src"
python run.py
```

## 预设格式（JSON）

参考 `presets` 目录中的 JSON 文件。

关键字段：
- `name`, `description`, `state_count`
- `states`, `alphabet`, `blank_symbol`
- `start_state`, `halt_states`
- `initial_tape`, `initial_head`
- `transitions`: `state/read -> next_state/write/move`

## 项目结构

- `src/turing_machine/core`：图灵机核心模型、纸带、执行器
- `src/turing_machine/app`：预设加载/导入导出服务
- `src/turing_machine/ui`：主窗体与可视化组件
- `presets`：内置预设
- `tests`：基础测试
