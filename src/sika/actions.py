"""Narrow, allowlisted Windows desktop actions."""

from __future__ import annotations

from collections.abc import Callable, Sequence
import subprocess


APP_COMMANDS: dict[str, tuple[str, ...]] = {
    "notepad": ("notepad.exe",),
    "calculator": ("calc.exe",),
    "explorer": ("explorer.exe",),
}


def launch_allowlisted_app(
    name: str,
    *,
    runner: Callable[..., object] = subprocess.Popen,
) -> bool:
    """Launch only a fixed executable; never pass user text to a command shell."""
    key = name.strip().lower()
    command: Sequence[str] | None = APP_COMMANDS.get(key)
    if command is None:
        raise ValueError(f"Application '{name}' is not allowlisted.")
    runner(list(command), shell=False, close_fds=True)
    return True
