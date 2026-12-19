"""MCP server composition root."""

from modules.mcp.src import (
    surface_asset_command,
    surface_execute_command,
    surface_get_config_command,
    surface_health_command,
    surface_help_page,
    surface_list_command,
    surface_prompt_command,
    surface_scene_command,
    surface_server_command,
    surface_start_command,
    surface_tool_command,
)

_surfaces = (
    surface_asset_command,
    surface_execute_command,
    surface_get_config_command,
    surface_health_command,
    surface_help_page,
    surface_list_command,
    surface_prompt_command,
    surface_scene_command,
    surface_server_command,
    surface_start_command,
    surface_tool_command,
)


def main() -> None:
    """Start the MCP server with the composed feature container."""
    from modules.mcp.src.root_mcp_container import create_mcp_feature
    from modules.mcp.src.surface_start_command import ServerStartSurface

    mcp_container = create_mcp_feature()
    ServerStartSurface.main(container=mcp_container)


if __name__ == "__main__":
    main()
