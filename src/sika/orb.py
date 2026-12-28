"""Draggable always-on-top SIKA status orb."""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QRadialGradient
from PySide6.QtWidgets import QWidget


class FloatingOrb(QWidget):
    activated = Signal()

    COLORS = {
        "idle": QColor("#8b82ff"),
        "listening": QColor("#55d6be"),
        "thinking": QColor("#8b82ff"),
        "working": QColor("#f0b45b"),
        "approval": QColor("#ff8c69"),
        "done": QColor("#67d391"),
        "error": QColor("#ff6b78"),
    }

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SIKA 2.2")
        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(84, 84)
        self.setToolTip("SIKA 2.2 — click to open or hide the assistant; drag to move")
        self.state = "idle"
        self._drag_offset: QPoint | None = None
        self._press_position: QPoint | None = None
        self._phase = 0
        self._timer = QTimer(self)
        self._timer.setInterval(45)
        self._timer.timeout.connect(self._animate)
        self._timer.start()

    def set_state(self, state: str) -> None:
        if state not in self.COLORS:
            raise ValueError(f"Unknown orb state: {state}")
        self.state = state
        self.update()

    def _animate(self) -> None:
        self._phase = (self._phase + 1) % 120
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = self.rect().center()
        color = self.COLORS[self.state]
        radius = 38 + (self._phase % 30) / 30 * 3
        glow = QRadialGradient(center, radius)
        halo = QColor(color)
        halo.setAlpha(65)
        glow.setColorAt(0, halo)
        halo.setAlpha(0)
        glow.setColorAt(1, halo)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(center, int(radius), int(radius))
        painter.setBrush(QColor("#111a2b"))
        painter.setPen(QColor(color).darker(125))
        painter.drawEllipse(center, 28, 28)
        core = QRadialGradient(center.x() - 8, center.y() - 9, 34)
        core.setColorAt(0, QColor(color).lighter(145))
        core.setColorAt(0.65, color)
        core.setColorAt(1, QColor(color).darker(155))
        painter.setBrush(core)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, 22, 22)
        painter.setPen(QColor("#101626"))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "S")
        painter.end()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self._press_position = event.globalPosition().toPoint()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self._press_position is not None:
            distance = (
                event.globalPosition().toPoint() - self._press_position
            ).manhattanLength()
            self._drag_offset = None
            self._press_position = None
            if distance < 8:
                self.activated.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def closeEvent(self, event) -> None:  # noqa: N802
        self._timer.stop()
        super().closeEvent(event)
