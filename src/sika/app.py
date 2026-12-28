"""SIKA 2.2 Windows desktop application."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from . import __version__
from .memory import MemoryStore
from .orb import FloatingOrb
from .security import PermissionPolicy


class SikaWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"SIKA {__version__} — Windows Assistant")
        self.resize(1000, 700)
        self.setMinimumSize(760, 540)
        self.memory = MemoryStore()
        self.policy = PermissionPolicy()
        self.orb = FloatingOrb()
        self.orb.activated.connect(self.toggle_window)
        self._build_ui()
        self.orb.show()
        QTimer.singleShot(0, self._position_orb)
        self.add_message("SIKA", "SIKA 2.2 is running. Type a request or use the floating orb.")

    def _build_ui(self) -> None:
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("◈  SIKA 2.2")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch(1)
        self.status = QLabel("● READY")
        self.status.setObjectName("status")
        header.addWidget(self.status)
        layout.addLayout(header)

        subtitle = QLabel("YOUR WINDOWS DESKTOP ASSISTANT")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        self.chat = QScrollArea()
        self.chat.setWidgetResizable(True)
        self.chat.setObjectName("chat")
        self.chat_body = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_body)
        self.chat_layout.addStretch(1)
        self.chat.setWidget(self.chat_body)
        layout.addWidget(self.chat, 1)

        row = QHBoxLayout()
        self.command = QLineEdit()
        self.command.setPlaceholderText("Try: remember Project: build SIKA 2.2")
        self.command.returnPressed.connect(self.submit_command)
        row.addWidget(self.command, 1)
        send = QPushButton("Send")
        send.clicked.connect(self.submit_command)
        row.addWidget(send)
        layout.addLayout(row)

        footer = QLabel("Local memory  •  Default-deny permissions  •  Windows-only")
        footer.setObjectName("subtitle")
        layout.addWidget(footer)
        self.setCentralWidget(root)
        self.setStyleSheet("""
            QMainWindow { background: #0b1020; }
            QWidget { color: #edf0ff; font-family: Segoe UI; font-size: 14px; }
            QLabel#title { font-size: 28px; font-weight: 700; color: #b9b2ff; }
            QLabel#subtitle { color: #8e98b5; font-size: 11px; letter-spacing: 2px; }
            QLabel#status { color: #69d9b7; font-weight: 700; }
            QScrollArea { background: #111a2b; border: 1px solid #27324b; border-radius: 14px; }
            QLineEdit { background: #172239; border: 1px solid #364563; border-radius: 10px; padding: 13px; }
            QPushButton { background: #7569dc; border: 0; border-radius: 10px; padding: 12px 22px; font-weight: 700; }
        """)

    def add_message(self, speaker: str, message: str) -> None:
        label = QLabel(f"{speaker}\n{message}")
        label.setWordWrap(True)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.chat_layout.insertWidget(max(0, self.chat_layout.count() - 1), label)

    def submit_command(self) -> None:
        command = self.command.text().strip()
        if not command:
            return
        self.command.clear()
        self.add_message("YOU", command)

        lower = command.lower()
        if lower.startswith("remember ") and ":" in command:
            title, content = command[9:].split(":", 1)
            try:
                self.memory.save(title, content)
                answer = f"Saved locally under '{title.strip()}'."
            except ValueError as exc:
                answer = str(exc)
        elif lower.startswith("recall "):
            query = command[7:].strip()
            found = self.memory.search(query, limit=5)
            answer = " ".join(f"{item.title}: {item.content[:400]}" for item in found)
            if not answer:
                answer = f"No saved memory matched '{query}'."
        else:
            decision = self.policy.evaluate("unknown_action", command)
            answer = (
                "I don't have a reviewed skill for that action yet, so I did not execute it. "
                f"{decision.reason}"
            )
        self.add_message("SIKA", answer)
        self.status.setText("● READY")

    def _position_orb(self) -> None:
        screen = QApplication.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self.orb.move(area.right() - self.orb.width() - 24, area.top() + 90)

    def toggle_window(self) -> None:
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self.showNormal()
            self.raise_()
            self.activateWindow()

    def closeEvent(self, event) -> None:  # noqa: N802
        self.orb.close()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("SIKA 2.2")
    window = SikaWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
