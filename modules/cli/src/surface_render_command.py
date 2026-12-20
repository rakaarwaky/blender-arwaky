"""CLI render command — Execute full frame render."""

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
    """Handle render command: execute full frame render."""
    registry = Registry.get_instance()
    error = registry.assert_active(args.filepath)
    if error:
        return _mask_error("state", "cli-409", error)

    if socket_client_factory is None:
        return _mask_error("connection", "cli-503", "Socket client factory is not configured")

    port = registry.get_port()
    params = {
        "output_path": args.output,
        "resolution_x": args.resolution_x,
        "resolution_y": args.resolution_y,
    }
    try:
        with socket_client_factory(port) as client:
            response = client.send_command("render", params)
            if response.get("status") != "success":
                return _mask_error("upstream", "cli-502", response.get("message", "Render failed"))
            if not os.path.exists(args.output):
                return _mask_error("unexpected", "cli-500", "Render file was not created")
            return {
                "success": True,
                "message": "Render completed",
                "filepath": args.output,
                "result": response.get("result"),
            }
    except ConnectionError:
        return _mask_error("connection", "cli-503", "Cannot connect to Blender — is it running?")
    except Exception:
        return _mask_error("unexpected", "cli-500")
