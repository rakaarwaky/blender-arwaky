"""Sculpting utility: shared executor helpers for all sculpting capability executors.

Provides the gateway error translation and event emission guard used by the six
sculpting executors, so each executor stays small and uniform.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Coroutine
from typing import Any

logger = logging.getLogger("BlenderMCPServer")

# Substrings that mark Blender-side mesh validation failures raised inside the
# generated Blender Python code. Single source of truth shared by the
# mesh_preamble in taxonomy_sculpting_code_builder_support.py and this
# translator, so a wording change in the generated preamble cannot silently
# break the ValueError boundary.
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


def _translate_returned_failure(operation: str, result: object) -> object:
    """Inspect a gateway return value for the addon's executed/error envelope.

    The real socket pipeline never raises for Blender-side failures: the addon
    catches exceptions in ``exec`` and returns ``{"executed": False,
    "error": ...}`` instead. Detect that envelope here so mesh-validation
    markers are translated to ValueError and any other failure to RuntimeError.
    """
    if not isinstance(result, dict) or "executed" not in result:
        return result
    if result.get("executed") is False:
        raise _translate_gateway_failure(operation, RuntimeError(str(result.get("error", "Blender execution failed"))))
    # Success envelope: unwrap to the JSON string printed by the generated code
    # ("" when nothing was printed) so parsers see the mutation payload, not
    # the raw envelope.
    return result.get("result", "")


async def execute_gateway_code(
    code_executor: Any,
    code: str,
    *,
    operation: str,
) -> object:
    """Execute generated Blender code through the injected code executor.

    Prefers ``execute_blender_code`` when the gateway exposes it, and falls
    back to ``execute_python`` for legacy gateways. Gateway failures are
    normalized to ValueError (mesh validation) or RuntimeError so callers
    never see raw Blender-internal errors.
    """
    try:
        if hasattr(code_executor, "execute_blender_code"):
            result: object = await code_executor.execute_blender_code(code)
        else:
            result = await code_executor.execute_python(code)
    except ValueError as exc:
        # Translate even when the gateway itself raises a ValueError carrying a
        # mesh-validation marker, so the caller always sees the canonical form.
        raise _translate_gateway_failure(operation, exc) from exc
    except Exception as exc:
        raise _translate_gateway_failure(operation, exc) from exc
    return _translate_returned_failure(operation, result)


def is_mesh_validation_failure(exc: Exception) -> bool:
    """Return True when the exception text carries a Blender-side mesh marker.

    Shared by the generated-code preamble (via the builder support module) and
    the translation layer so both sides check the same markers.
    """
    text = str(exc)
    return any(marker in text for marker in _MESH_ERROR_MARKERS)


async def emit_event_safely(
    event_emitter: Callable[[object], Coroutine[object, object, object]] | None,
    event: object,
    operation: str,
) -> None:
    """Emit a domain event; a failing emitter never blocks the mutation result.

    ``event_emitter`` is an async callable taking the event (or ``None`` for
    callers without an emitter); a raising call logs a warning with full
    traceback and the mutation result is returned unchanged.
    """
    if event_emitter is None:
        return
    try:
        emit = getattr(event_emitter, "emit", event_emitter)
        await emit(event)
    except Exception:
        logger.warning(
            "Failed to emit sculpting event for operation=%s",
            operation,
            exc_info=True,
        )
