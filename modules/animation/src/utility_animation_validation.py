"""Animation capability shared validation and gateway result helpers.

Plain validators plus one shared gateway result guard used by every
animation capability executor (FR-Animation-001..008).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.animation.src.taxonomy_animation_constant import (
    MAX_FRAME,
    MAX_LIMIT,
    MAX_NAME_LENGTH,
    MIN_FRAME,
    MIN_LIMIT,
)


def bounded_limit(value: int) -> int:
    """Validate a bounded list limit (1..1000)."""
    limit = int(value)
    if not MIN_LIMIT <= limit <= MAX_LIMIT:
        raise ValueError("limit must be between 1 and 1000")
    return limit


def bounded_name(value: str, label: str) -> str:
    """Validate a stripped, bounded Blender data-block name (1..256 chars)."""
    name = str(value).strip()
    if not name or len(name) > MAX_NAME_LENGTH:
        raise ValueError(f"{label} must be 1-256 characters")
    return name


def bounded_frame(value: int) -> int:
    """Validate a Blender frame number (-100000..100000)."""
    frame = int(value)
    if not MIN_FRAME <= frame <= MAX_FRAME:
        raise ValueError(f"frame must be between {MIN_FRAME} and {MAX_FRAME}")
    return frame


def bounded_float(value: float, label: str, minimum: float, maximum: float) -> float:
    """Validate a bounded float between minimum and maximum."""
    number = float(value)
    if not minimum <= number <= maximum:
        raise ValueError(f"{label} must be between {minimum} and {maximum}")
    return number


def ensure_mapping_result(
    result: object, error_message: str = "Gateway returned a non-object animation result"
) -> Mapping[str, Any]:
    """Reject non-Mapping gateway results with a RuntimeError.

    AES402: gateway results are typed as Mapping[str, Any] so executor
    coercions (int/float/bool/str/iteration) remain mypy-clean; the
    runtime Mapping guard still rejects non-Mapping responses.
    """
    if not isinstance(result, Mapping):
        raise RuntimeError(error_message)
    return result
