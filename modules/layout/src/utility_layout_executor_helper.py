"""Layout utility: shared Blender code execution and event emission helpers."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.taxonomy_gateway_vo import CodeExecutionVO

from .taxonomy_layout_error import LayoutError, LayoutExecutionError

logger = logging.getLogger(__name__)


async def _call_maybe_coro(fn: object, *args: object) -> object:
    if not callable(fn):
        return None
    result = fn(*args)
    if inspect.isawaitable(result):
        return await result
    return result


async def execute_layout_code(code_executor: object, code: object, operation_label: str) -> object:
    """Execute generated Blender Python code via the gateway executor."""
    exec_fn = getattr(code_executor, "execute_blender_code", None)
    if not callable(exec_fn):
        raise LayoutExecutionError(f"{operation_label}: code_executor has no execute_blender_code method")
    try:
        request = CodeExecutionVO(code=str(code))
        return await _call_maybe_coro(exec_fn, request)
    except (LayoutError, RuntimeError):
        raise
    except Exception as exc:
        logger.exception("%s gateway failure", operation_label)
        raise LayoutExecutionError(f"{operation_label} failed: {exc}") from exc


async def emit_layout_event(event_emitter: object | None, event: object) -> None:
    """Emit a layout domain event if an event emitter is configured.

    G-5: restores the pre-extraction failure isolation — a raising (or absent)
    emitter is logged and swallowed so a buggy subscriber cannot fail the
    layout operation that owns the event.
    """
    if event_emitter is None:
        return
    emit_fn = getattr(event_emitter, "emit", None)
    if not callable(emit_fn):
        return
    try:
        await _call_maybe_coro(emit_fn, event)
    except Exception as exc:
        logger.warning("layout event emission failed: %s", exc)
