"""Unit tests for McpContainer routing of asset management actions."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from modules.asset.src.taxonomy_asset_vo import AssetMetadataVO
from modules.mcp.src.root_mcp_container import create_mcp_feature
from modules.shared.src.taxonomy_core_vo import SuccessFlag, ToolName


@pytest.mark.asyncio
async def test_mcp_container_wires_asset_into_routing() -> None:
    container = create_mcp_feature()
    assert container.asset is not None
    assert container.routing._asset is container.asset

    mock_asset = MagicMock()
    mock_asset.execute = AsyncMock(
        return_value=AssetMetadataVO(
            datablock_type="OBJECT",
            name="Cube",
            is_asset=True,
            success=SuccessFlag(True),
        )
    )
    container.routing._asset = mock_asset
    result = await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "mark_asset", "args": {"datablock_type": "OBJECT", "name": "Cube"}},
    )
    assert result["is_asset"] is True
    assert result["success"] is True
    mock_asset.execute.assert_awaited_once()
