from __future__ import annotations

import math
from typing import Dict, Tuple

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsScene, QGraphicsSimpleTextItem, QGraphicsView

from turing_machine.core.models import TransitionKey, TransitionValue


class GraphView(QGraphicsView):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setRenderHint(QPainter.Antialiasing)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setMinimumHeight(220)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self._node_items: Dict[str, QGraphicsEllipseItem] = {}
        self._edge_items: Dict[Tuple[str, str], QGraphicsLineItem] = {}

    def wheelEvent(self, event) -> None:  # noqa: N802
        if event.angleDelta().y() > 0:
            self.scale(1.1, 1.1)
        else:
            self.scale(0.9, 0.9)

    def reset_view(self) -> None:
        self.resetTransform()
        self.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)

    def load_machine(self, states, transitions: Dict[TransitionKey, TransitionValue], current_state: str | None = None, recent_edge: Tuple[str, str] | None = None) -> None:
        self.scene.clear()
        self._node_items.clear()
        self._edge_items.clear()

        ordered_states = sorted(states)
        count = max(1, len(ordered_states))
        radius = 120
        center = QPointF(0, 0)
        positions: Dict[str, QPointF] = {}

        for idx, state in enumerate(ordered_states):
            angle = 2 * math.pi * idx / count
            positions[state] = QPointF(center.x() + radius * math.cos(angle), center.y() + radius * math.sin(angle))

        for (state, _read), (next_state, _write, _move) in transitions.items():
            if state not in positions or next_state not in positions:
                continue
            p1 = positions[state]
            p2 = positions[next_state]
            line = self.scene.addLine(p1.x(), p1.y(), p2.x(), p2.y(), QPen(QColor("#8b8b8b"), 1.5))
            self._edge_items[(state, next_state)] = line

        for state, pos in positions.items():
            node = self.scene.addEllipse(pos.x() - 22, pos.y() - 22, 44, 44, QPen(QColor("#2d2d2d"), 1.5), QBrush(QColor("#e7f0d8")))
            label = QGraphicsSimpleTextItem(state)
            label.setPos(pos.x() - 14, pos.y() - 10)
            self.scene.addItem(label)
            self._node_items[state] = node

        self.highlight(current_state, recent_edge)
        self.reset_view()

    def highlight(self, current_state: str | None, recent_edge: Tuple[str, str] | None) -> None:
        for state, item in self._node_items.items():
            color = QColor("#e7f0d8")
            if state == current_state:
                color = QColor("#ffcf6b")
            item.setBrush(QBrush(color))

        for edge, line in self._edge_items.items():
            pen = QPen(QColor("#8b8b8b"), 1.5)
            if recent_edge and edge == recent_edge:
                pen = QPen(QColor("#c74a3c"), 2.5)
            line.setPen(pen)
