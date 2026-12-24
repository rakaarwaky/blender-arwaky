"""Layout taxonomy domain errors."""

from __future__ import annotations


class LayoutError(Exception):
    """Base domain error catch-all for all layout feature exceptions."""


class LayoutValidationError(ValueError, LayoutError):
    """Validation error for invalid layout inputs, bounds, or references."""


class LayoutExecutionError(RuntimeError, LayoutError):
    """Execution error for gateway failures, headless mode, or missing viewport."""
