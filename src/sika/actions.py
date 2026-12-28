"""Narrow, allowlisted Windows desktop actions."""

from __future__ import annotations

import subprocess
from collections.abc import Callable


APP_COMMANDS: dict[str, tuple[str, ...]] = {
    "notepad": ("notepad.exe",),
    "calculator": ("calc.exe",),
    "explorer": ("explorer.exe",),
}


def launch_allowlisted_app(
    name: str,
    *,
    runner: Callable[..., object] | None = None,
) -> bool:
    """Launch only a fixed executable; never pass user text to a command shell."""
    key = name.strip().lower()
    command = APP_COMMANDS.get(key)
    if command is None:
        raise ValueError(f"Application '{name}' is not allowlisted.")
    process_runner = subprocess.Popen if runner is None else runner
    process_runner(list(command), shell=False, close_fds=True)
    return True
