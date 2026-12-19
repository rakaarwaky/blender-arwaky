"""CLI entry — Blender process management, commands, and utilities."""

from __future__ import annotations

from typing import TYPE_CHECKING

from modules.shared.src.cli.utility_cli_process import (
    find_blender,
    is_running,
    kill_blender,
    launch_blender,
)

if TYPE_CHECKING:
    from modules.cli.src.utility_cli_registry import Registry
    from modules.gateway.src.capabilities_socket_client import BlenderSocketClient


def _registry() -> Registry:
    """Return the CLI registry singleton (lazy import to respect layer boundaries)."""
    from modules.cli.src.utility_cli_registry import Registry
    return Registry()


def _socket_client(port: int) -> BlenderSocketClient:
    """Return a BlenderSocketClient for the given port (lazy import)."""
    from modules.gateway.src.capabilities_socket_client import BlenderSocketClient
    return BlenderSocketClient(port=port)


__all__ = [
    "close_handle",
    "find_blender",
    "init_handle",
    "is_running",
    "kill_blender",
    "launch_blender",
    "launch_handle",
    "render_handle",
    "run_handle",
    "screenshot_handle",
    "status_handle",
    "_registry",
    "_socket_client",
]

# Command handlers — imported from surface_*_command modules for module-level access
from . import (
    surface_close_command,
    surface_init_command,
    surface_launch_command,
    surface_render_command,
    surface_run_command,
    surface_screenshot_command,
    surface_status_command,
)

close_handle = surface_close_command.handle
init_handle = surface_init_command.handle
launch_handle = surface_launch_command.handle
render_handle = surface_render_command.handle
run_handle = surface_run_command.handle
screenshot_handle = surface_screenshot_command.handle
status_handle = surface_status_command.handle
