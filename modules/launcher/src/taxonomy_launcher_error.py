"""Launcher domain — Error types for process lifecycle operations.

All errors subclass LauncherError with explicit error codes.
"""

from __future__ import annotations

from modules.shared.src.taxonomy_core_vo import ErrorMessage, ErrorString

from .taxonomy_launcher_constant import (
    LAUNCHER_EVENT_CORRUPT_STATE_DETECTED,
    LAUNCHER_EVENT_SHUTDOWN_ESCALATION,
    LAUNCHER_EVENT_STATUS_CHECKED,
)


class LauncherError(Exception):
    """Base error for all launcher-domain exceptions."""

    _EVENT_CATEGORY: str = LAUNCHER_EVENT_STATUS_CHECKED

    def __init__(self, code: ErrorString, message: ErrorMessage, details: dict | None = None) -> None:
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(f"[{code}] {message}")

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "details": self.details}


# ─── Process Not Running ───────────────────────────────────


class BlenderNotRunningError(LauncherError):
    """Raised when an operation expects a Blender process that is absent."""

    def __init__(self, message: ErrorMessage = "Blender process not running", details: dict | None = None) -> None:
        super().__init__("blender_not_running", message, details)


# ─── State Errors ──────────────────────────────────────────


class StateError(LauncherError):
    """Raised for invalid, corrupt, or conflicting runtime state."""

    def __init__(self, message: ErrorMessage = "Invalid runtime state", details: dict | None = None) -> None:
        super().__init__("state_error", message, details)


# ─── Configuration Errors ──────────────────────────────────


class LauncherConfigError(LauncherError):
    """Raised when Blender path is not configured, locatable, or invalid."""

    def __init__(self, message: ErrorMessage = "Launcher configuration error", details: dict | None = None) -> None:
        super().__init__("configuration_error", message, details)


# ─── Timeout Errors ────────────────────────────────────────


class LaunchTimeoutError(LauncherError):
    """Raised when readiness is not confirmed within launch timeout."""

    def __init__(self, message: ErrorMessage = "Launch readiness timeout", details: dict | None = None) -> None:
        super().__init__("launch_timeout", message, details)


class ShutdownTimeoutError(LauncherError):
    """Raised when graceful shutdown exceeds timeout and force is disallowed."""

    _EVENT_CATEGORY: str = LAUNCHER_EVENT_SHUTDOWN_ESCALATION

    def __init__(self, message: ErrorMessage = "Shutdown timeout", details: dict | None = None) -> None:
        super().__init__("shutdown_timeout", message, details)


# ─── Launch / Spawn Errors ─────────────────────────────────


class LaunchError(LauncherError):
    """Raised when the process cannot be spawned or exits during startup."""

    def __init__(self, message: ErrorMessage = "Launch failed", details: dict | None = None) -> None:
        super().__init__("launch_error", message, details)


# ─── Validation Errors ─────────────────────────────────────


class ExecutableValidationError(LauncherError):
    """Raised when a candidate executable fails authenticity/permission/version checks."""

    _EVENT_CATEGORY: str = LAUNCHER_EVENT_CORRUPT_STATE_DETECTED

    def __init__(self, message: ErrorMessage = "Executable validation failed", details: dict | None = None) -> None:
        super().__init__("validation_error", message, details)


# ─── Termination Errors ────────────────────────────────────


class TerminationError(LauncherError):
    """Raised when force termination is attempted but the process cannot be stopped."""

    def __init__(self, message: ErrorMessage = "Termination failed", details: dict | None = None) -> None:
        super().__init__("termination_error", message, details)
