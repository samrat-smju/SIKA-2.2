"""SIKA 2.2 Windows desktop application."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from . import __version__
from .actions import launch_allowlisted_app
from .memory import MemoryStore
from .orb import FloatingOrb
from .providers import AIProviderClient
from .security import PermissionPolicy
from .voice import VoiceService


class VoiceWorker(QThread):
    recognized = Signal(str)
    failed = Signal(str)

    def __init__(self, language: str) -> None:
        super().__init__()
        self.language = language

    def run(self) -> None:
        try:
            self.recognized.emit(VoiceService(self.language).listen_once())
        except RuntimeError as error:
            self.failed.emit(str(error))


class AIWorker(QThread):
    completed = Signal(str)
    failed = Signal(str)

    def __init__(self, prompt: str) -> None:
        super().__init__()
        self.prompt = prompt

    def run(self) -> None:
        try:
            self.completed.emit(AIProviderClient().complete(self.prompt))
        except (RuntimeError, ValueError) as error:
            self.failed.emit(str(error))


class SpeechWorker(QThread):
    failed = Signal(str)

    def __init__(self, text: str) -> None:
        super().__init__()
        self.text = text

    def run(self) -> None:
        try:
            VoiceService().speak(self.text)
        except RuntimeError as error:
            self.failed.emit(str(error))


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
        self.command.setPlaceholderText("Ask SIKA anything, or try: open Notepad")
        self.command.returnPressed.connect(self.submit_command)
        row.addWidget(self.command, 1)
        self.language = QComboBox()
        self.language.addItem("English", "en")
        self.language.addItem("বাংলা", "bn")
        row.addWidget(self.language)
        self.speak_replies = QCheckBox("Speak replies")
        row.addWidget(self.speak_replies)
        self.mic = QPushButton("🎙 Talk")
        self.mic.clicked.connect(self.start_voice_input)
        row.addWidget(self.mic)
        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.submit_command)
        row.addWidget(self.send_button)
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
        if lower in {"open notepad", "open calculator", "open explorer"}:
            app_name = lower.removeprefix("open ").strip()
            try:
                launch_allowlisted_app(app_name)
                answer = f"Opened {app_name}."
            except (OSError, ValueError) as exc:
                answer = f"Could not open {app_name}: {exc}"
        elif lower.startswith("remember ") and ":" in command:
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
            self.command.setEnabled(False)
            self.send_button.setEnabled(False)
            self.mic.setEnabled(False)
            self.status.setText("● THINKING")
            self.orb.set_state("thinking")
            self.ai_worker = AIWorker(command)
            self.ai_worker.completed.connect(self.on_ai_completed)
            self.ai_worker.failed.connect(self.on_ai_failed)
            self.ai_worker.finished.connect(self.on_ai_finished)
            self.ai_worker.start()
            return
        self.add_message("SIKA", answer)
        if self.speak_replies.isChecked() and (
            not hasattr(self, "speech_worker") or not self.speech_worker.isRunning()
        ):
            self.speech_worker = SpeechWorker(answer)
            self.speech_worker.failed.connect(self.on_voice_failed)
            self.speech_worker.start()
        self.status.setText("● READY")

    def on_ai_completed(self, answer: str) -> None:
        self.add_message("SIKA", answer)
        if self.speak_replies.isChecked() and (
            not hasattr(self, "speech_worker") or not self.speech_worker.isRunning()
        ):
                self.speech_worker = SpeechWorker(answer)
                self.speech_worker.failed.connect(self.on_voice_failed)
                self.speech_worker.start()

    def on_ai_failed(self, message: str) -> None:
        self.add_message("SIKA", message)

    def on_ai_finished(self) -> None:
        self.command.setEnabled(True)
        self.send_button.setEnabled(True)
        self.mic.setEnabled(True)
        self.status.setText("● READY")
        self.orb.set_state("idle")

    def start_voice_input(self) -> None:
        if hasattr(self, "voice_worker") and self.voice_worker.isRunning():
            return
        self.mic.setEnabled(False)
        self.status.setText("● LISTENING")
        self.orb.set_state("listening")
        self.voice_worker = VoiceWorker(str(self.language.currentData()))
        self.voice_worker.recognized.connect(self.on_voice_recognized)
        self.voice_worker.failed.connect(self.on_voice_failed)
        self.voice_worker.finished.connect(self.on_voice_finished)
        self.voice_worker.start()

    def on_voice_recognized(self, text: str) -> None:
        self.command.setText(text)
        self.add_message("VOICE", text)
        self.submit_command()

    def on_voice_failed(self, message: str) -> None:
        self.add_message("SIKA", message)

    def on_voice_finished(self) -> None:
        self.mic.setEnabled(True)
        self.status.setText("● READY")
        self.orb.set_state("idle")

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

    def closeEvent(self, event) -> None:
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
