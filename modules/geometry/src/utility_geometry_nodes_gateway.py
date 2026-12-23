"""Shared gateway transport helper for Geometry Nodes subsystem executors."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


async def execute_geometry_code(code_executor: Any, code: str) -> Mapping[str, Any]:
    """Execute generated Geometry Nodes code through the injected gateway and verify a Mapping result."""
    result = await code_executor.execute_blender_code(code)
    if not isinstance(result, Mapping):
        raise RuntimeError("Gateway returned a non-object Geometry Nodes result")
    return result
