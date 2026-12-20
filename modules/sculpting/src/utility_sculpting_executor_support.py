"""Sculpting utility: shared executor helpers for all sculpting capability executors.

Provides the gateway error translation and event emission guard used by the six
sculpting executors, so each executor stays small and uniform.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("BlenderMCPServer")

# Substrings that mark Blender-side mesh validation failures raised inside the
# generated Blender Python code (see utility_sculpting_code_builder._mesh_preamble).
_MESH_ERROR_MARKERS: tuple[str, ...] = ("Object not found:", "Object is not a mesh:")


def _translate_gateway_failure(operation: str, exc: Exception) -> Exception:
    """Translate a Blender gateway execution failure to a clean Python error.

    Mesh validation failures raised inside the generated Blender code are
    surfaced to the Python API boundary as ValueError, per FR-Sculpting edge
    cases. All other gateway failures become RuntimeError.
    """
    text = str(exc)
    if any(marker in text for marker in _MESH_ERROR_MARKERS):
        return ValueError(text)
    return RuntimeError(f"Sculpting {operation} gateway failure: {exc}")


async def execute_gateway_code(
    code_executor: Any,
    code: str,
    *,
    operation: str,
) -> object:
    """Execute generated Blender code through the injected code executor.

    Prefers ``execute_blender_code`` when the gateway exposes it, and falls
    back to ``execute_python`` for legacy gateways.
    """
    try:
        if hasattr(code_executor, "execute_blender_code"):
            return await code_executor.execute_blender_code(code)
        return await code_executor.execute_python(code)
    except ValueError:
        raise
    except Exception as exc:
        raise _translate_gateway_failure(operation, exc) from exc


async def emit_event_safely(
    event_emitter: Any,
    event: Any,
    operation: str,
) -> None:
    """Emit a domain event; a failing emitter never blocks the mutation result."""
    if event_emitter is None:
        return
    try:
        await event_emitter.emit(event)
    except Exception:
        logger.warning(
            "Failed to emit sculpting event for operation=%s",
            operation,
            exc_info=True,
        )
