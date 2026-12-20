"""CLI screenshot command — Capture viewport screenshot."""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

from modules.cli.src.surface_cli_store import Registry


def _mask_error(category: str, ref: str, message: str = "Operation failed") -> dict[str, object]:
    return {"success": False, "error": message, "category": category, "ref": ref}


def handle(
    args: object,
    _dispatcher: object | None = None,
    socket_client_factory: Callable[[int], Any] | None = None,
) -> dict[str, object]:
    """Handle screenshot command: capture viewport screenshot."""
    registry = Registry.get_instance()
    error = registry.assert_active(args.filepath)
    if error:
        return _mask_error("state", "cli-409", error)

    if socket_client_factory is None:
        return _mask_error("connection", "cli-503", "Socket client factory is not configured")

    port = registry.get_port()
    params = {
        "filepath": args.output,
        "max_size": args.max_size,
        "view_angle": args.view_angle,
        "shading_mode": args.shading,
        "show_overlays": not args.no_overlays,
        "focus_object": args.focus_object,
    }

    try:
        with socket_client_factory(port) as client:
            response = client.send_command("get_viewport_screenshot", params)
            if response.get("status") != "success":
                return _mask_error("upstream", "cli-502", response.get("message", "Screenshot failed"))
            if os.path.exists(args.output):
                return {
                    "success": True,
                    "message": "Screenshot saved",
                    "filepath": args.output,
                    "result": response.get("result"),
                }
            return _mask_error("unexpected", "cli-500", "Screenshot file was not created")
    except ConnectionError:
        return _mask_error("connection", "cli-503", "Cannot connect to Blender — is it running?")
    except Exception:
        return _mask_error("unexpected", "cli-500")
