"""Optional microphone recognition and speech output for SIKA.

Speech recognition currently uses Google's hosted recognition endpoint. It requires
internet access; no audio is intentionally persisted by this module.
"""

from __future__ import annotations

from dataclasses import dataclass


def language_tag(language: str) -> str:
    """Map the UI language choice to a speech-recognition locale."""
    tags = {"bn": "bn-BD", "en": "en-US"}
    try:
        return tags[language.strip().lower()]
    except KeyError as error:
        raise ValueError(f"Unsupported language: {language}") from error


@dataclass(slots=True)
class VoiceService:
    """Thin optional-dependency wrapper; importing SIKA never requires microphone packages."""

    language: str = "en"

    def listen_once(self, timeout: int = 5, phrase_time_limit: int = 12) -> str:
        try:
            import speech_recognition as sr
        except ImportError as error:
            raise RuntimeError(
                'Voice support is optional. Install it with: pip install -e ".[voice]"'
            ) from error

        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as microphone:
                recognizer.adjust_for_ambient_noise(microphone, duration=0.4)
                audio = recognizer.listen(
                    microphone, timeout=timeout, phrase_time_limit=phrase_time_limit
                )
            return recognizer.recognize_google(audio, language=language_tag(self.language))
        except sr.WaitTimeoutError as error:
            raise RuntimeError("No speech detected before the listening timeout.") from error
        except sr.UnknownValueError as error:
            raise RuntimeError("I couldn't understand that speech. Please try again.") from error
        except sr.RequestError as error:
            raise RuntimeError(f"Speech recognition service unavailable: {error}") from error
        except OSError as error:
            raise RuntimeError(f"Microphone is unavailable: {error}") from error

    def speak(self, text: str) -> None:
        if not text.strip():
            return
        try:
            import pyttsx3
        except ImportError as error:
            raise RuntimeError(
                'Speech output is optional. Install it with: pip install -e ".[voice]"'
            ) from error

        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        engine.stop()
