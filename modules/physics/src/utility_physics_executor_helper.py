"""Shared validation and gateway execution helpers for physics executors."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any


def require_finite_float(value: float, name: str) -> float:
    """Convert to float and reject NaN/Inf."""
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be a finite number")
    return num


def non_empty_str(value: Any) -> str | None:
    """Normalize falsy or None values to None, otherwise return str(value)."""
    return str(value) if value else None


async def execute_gateway_code(
    code_executor: Any,
    code: str,
) -> Mapping[str, Any]:
    """Execute generated Blender Python code and validate the Mapping response."""
    result = await code_executor.execute_blender_code(code)
    if not isinstance(result, Mapping):
        raise RuntimeError("Gateway returned a non-object physics result")
    return result
