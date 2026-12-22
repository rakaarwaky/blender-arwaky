"""Render utility: shared CLI/MCP render action dispatch and VO coercion."""

from __future__ import annotations

import asyncio
from dataclasses import asdict, fields, is_dataclass
from typing import Any

from modules.render.src.taxonomy_render_vo import (
    BakeVO,
    CameraConfigVO,
    ColorManagementVO,
    FreestyleVO,
    HdriConfigVO,
    RenderSceneVO,
    RenderSettingsVO,
    ViewLayerVO,
    ViewportCaptureVO,
)

RENDER_ACTION_SPECS: dict[str, tuple[str, type[Any]]] = {
    "capture_viewport": ("capture_viewport", ViewportCaptureVO),
    "get_viewport_screenshot": ("capture_viewport", ViewportCaptureVO),
    "render_scene": ("render_scene", RenderSceneVO),
    "render": ("render_scene", RenderSceneVO),
    "configure_camera": ("configure_camera", CameraConfigVO),
    "configure_hdri": ("configure_hdri", HdriConfigVO),
    "setup_environment": ("configure_hdri", HdriConfigVO),
    "configure_render_settings": ("configure_render_settings", RenderSettingsVO),
    "set_render_settings": ("configure_render_settings", RenderSettingsVO),
    "configure_view_layer": ("configure_view_layer", ViewLayerVO),
    "configure_color_management": ("configure_color_management", ColorManagementVO),
    "bake_objects": ("bake_objects", BakeVO),
    "configure_freestyle": ("configure_freestyle", FreestyleVO),
}

_PARAM_ALIASES: dict[str, dict[str, str]] = {
    "get_viewport_screenshot": {"filepath": "output_path", "shading_mode": "shading"},
    "setup_environment": {"hdri_id": "hdri_path"},
}

_TUPLE_FIELDS: frozenset[str] = frozenset({"passes", "target_objects", "modules", "color"})


def _prepare_params(action_name: str, vo_cls: type[Any], params: dict[str, object]) -> dict[str, object]:
    aliases = _PARAM_ALIASES.get(action_name, {})
    allowed = {f.name for f in fields(vo_cls)}
    coerced: dict[str, object] = {}
    unknown: list[str] = []
    for key, value in params.items():
        mapped_key = aliases.get(key, key)
        if mapped_key not in allowed:
            unknown.append(key)
            continue
        if mapped_key in _TUPLE_FIELDS and isinstance(value, list):
            coerced[mapped_key] = tuple(value)
        else:
            coerced[mapped_key] = value
    if unknown:
        raise ValueError(f"Unknown parameter(s) for {action_name}: {', '.join(sorted(unknown))}")
    return coerced


async def dispatch_render_action_async(
    render: Any,
    action_name: str,
    params: dict[str, object],
) -> dict[str, Any]:
    """Validate/coerce params, invoke the matching IRenderAggregate method, and return a dict."""
    spec = RENDER_ACTION_SPECS.get(action_name)
    if spec is None:
        return {
            "success": False,
            "category": "validation_error",
            "error": f"render action not supported: {action_name}",
        }

    method_name, vo_cls = spec
    try:
        coerced = _prepare_params(action_name, vo_cls, params)
        request = vo_cls(**coerced)
    except (TypeError, ValueError) as exc:
        return {"success": False, "category": "validation_error", "error": str(exc)}

    try:
        method = getattr(render, method_name)
        result = await method(request)
    except ConnectionError as exc:
        return {"success": False, "category": "connection", "error": str(exc)}
    except Exception as exc:
        return {"success": False, "category": "unexpected", "error": str(exc)}

    if is_dataclass(result) and not isinstance(result, type):
        return asdict(result)
    return result if isinstance(result, dict) else {"result": result}


def dispatch_render_action_sync(
    render: Any,
    action_name: str,
    params: dict[str, object],
) -> dict[str, Any]:
    """Synchronous wrapper for dispatch_render_action_async.

    Must not be called from a running event loop; use
    `dispatch_render_action_async` there instead (e.g. MCP routing).
    """
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(dispatch_render_action_async(render, action_name, params))
    raise RuntimeError(
        "dispatch_render_action_sync cannot be called from a running event loop; "
        "use dispatch_render_action_async instead"
    )
