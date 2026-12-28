"""Default-deny action policy for Windows automation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import ClassVar


class Risk(str, Enum):
    SAFE = "safe"
    CONFIRM = "confirm"
    DESTRUCTIVE = "destructive"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class PermissionDecision:
    action: str
    target: str
    risk: Risk
    allowed: bool
    requires_approval: bool
    reason: str


class PermissionPolicy:
    """Classify actions; unknown operations are blocked rather than guessed safe."""

    SAFE_APPS: ClassVar[set[str]] = {"notepad", "calculator", "explorer"}
    SAFE_ACTIONS: ClassVar[set[str]] = {"tell_time", "search_web"}
    CONFIRM_ACTIONS: ClassVar[set[str]] = {"move_file", "rename_file", "send_message", "type_text"}
    DESTRUCTIVE_ACTIONS: ClassVar[set[str]] = {
        "delete_file",
        "install_software",
        "change_security_settings",
        "purchase",
    }

    def evaluate(self, action: str, target: str = "") -> PermissionDecision:
        action = action.strip().lower()
        target = target.strip()

        if action == "open_app":
            if target.lower() in self.SAFE_APPS:
                return PermissionDecision(
                    action, target, Risk.SAFE, True, False, "App is on the SIKA allowlist."
                )
            return self._blocked(action, target, "This application is not on the allowlist.")

        if action in self.SAFE_ACTIONS:
            return PermissionDecision(action, target, Risk.SAFE, True, False, "Low-risk action.")

        if action in self.CONFIRM_ACTIONS:
            return PermissionDecision(
                action, target, Risk.CONFIRM, True, True,
                "This action can affect other data or people; ask before execution.",
            )

        if action in self.DESTRUCTIVE_ACTIONS:
            return PermissionDecision(
                action, target, Risk.DESTRUCTIVE, True, True,
                "Destructive or consequential action; explicit approval is mandatory.",
            )

        return self._blocked(action, target, "Unknown actions and arbitrary shell execution are blocked.")

    @staticmethod
    def _blocked(action: str, target: str, reason: str) -> PermissionDecision:
        return PermissionDecision(action, target, Risk.BLOCKED, False, True, reason)
