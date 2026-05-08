from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from turing_machine.ui.main_window import MainWindow


def run() -> int:
    app = QApplication(sys.argv)
    base_dir = Path(__file__).resolve().parents[2]
    window = MainWindow(base_dir)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(run())
