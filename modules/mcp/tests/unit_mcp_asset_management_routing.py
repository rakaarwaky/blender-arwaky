"""Unit tests for McpContainer routing of asset management actions."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from modules.asset.src.contract_asset_aggregate import IAssetAggregate
from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogRequestVO,
    AssetExtractArchiveVO,
    AssetFilePackRequestVO,
    AssetImportBlenderVO,
    AssetLibraryLinkRequestVO,
    AssetMarkRequestVO,
    AssetMetadataVO,
)
from modules.mcp.src.root_mcp_container import create_mcp_feature
from modules.shared.src.taxonomy_core_vo import (
    AssetCollectionName,
    AssetFormatHint,
    AssetName,
    DuplicatePolicy,
    FilePath,
    SuccessFlag,
    ToolName,
)


@pytest.mark.asyncio
async def test_mcp_container_wires_asset_into_routing() -> None:
    container = create_mcp_feature()
    assert container.asset is not None
    assert container.routing._asset is container.asset

    mock_asset = MagicMock(spec=IAssetAggregate)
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
    sent_vo = mock_asset.execute.call_args[0][0]
    assert isinstance(sent_vo, AssetMarkRequestVO)
    assert sent_vo.operation == "mark"


@pytest.mark.asyncio
async def test_mcp_routing_import_asset_and_all_management_actions() -> None:
    container = create_mcp_feature()
    mock_asset = MagicMock(spec=IAssetAggregate)
    mock_asset.import_asset = AsyncMock(
        return_value=AssetImportBlenderVO(
            file_path=FilePath("/tmp/chair.glb"),
            asset_type="model",
            target_collection=AssetCollectionName("Props"),
            scale_normalization=True,
            duplicate_policy=DuplicatePolicy("skip"),
            format_hint=AssetFormatHint("GLB"),
            asset_name=AssetName("Chair"),
            success=True,
        )
    )
    mock_asset.execute = AsyncMock(
        return_value=AssetMetadataVO(datablock_type="OBJECT", name="Cube", is_asset=True, success=SuccessFlag(True))
    )
    container.routing._asset = mock_asset

    imported = await container.routing.route_tool_call(
        ToolName("execute_command"),
        {
            "action": "import_asset",
            "args": {
                "file_path": "/tmp/chair.glb",
                "asset_type": "model",
                "target_collection": "Props",
                "scale_normalization": True,
                "duplicate_policy": "skip",
                "format_hint": "GLB",
                "asset_name": "Chair",
            },
        },
    )
    assert imported["success"] is True
    import_vo = mock_asset.import_asset.call_args[0][0]
    assert isinstance(import_vo, AssetImportBlenderVO)
    assert import_vo.target_collection == AssetCollectionName("Props")
    assert import_vo.scale_normalization is True

    for action_name, args in (
        ("clear_asset", {"name": "Cube"}),
        ("add_asset_tag", {"name": "Cube", "tag": "wood"}),
        ("remove_asset_tag", {"name": "Cube", "tag": "wood"}),
        ("generate_asset_preview", {"name": "Cube"}),
        ("create_catalog", {"catalog_path": "Props/Chairs"}),
        ("delete_catalog", {"catalog_uuid": "u-1"}),
        ("save_catalogs", {}),
        ("refresh_library", {}),
        ("install_bundle", {"bundle_path": "/tmp/b.zip"}),
        ("link_datablocks", {"filepath": "/tmp/lib.blend", "item_names": ["Chair"]}),
        ("append_datablocks", {"filepath": "/tmp/lib.blend", "item_names": ["Chair"]}),
        ("list_libraries", {"limit": 10}),
        ("pack_all", {}),
        ("unpack_all", {"unpack_method": "USE_LOCAL"}),
        ("find_missing_files", {"target_directory": "/tmp/tex"}),
        ("normalize_external_paths", {"path_mode": "absolute"}),
    ):
        await container.routing.route_tool_call(
            ToolName("execute_command"),
            {"action": action_name, "args": args},
        )
    assert mock_asset.execute.await_count == 16


@pytest.mark.asyncio
async def test_mcp_routing_asserts_constructed_vo_fields_and_extract_forwarding() -> None:
    container = create_mcp_feature()
    mock_asset = MagicMock(spec=IAssetAggregate)
    mock_asset.execute = AsyncMock(
        return_value=AssetMetadataVO(datablock_type="OBJECT", name="Cube", is_asset=True, success=SuccessFlag(True))
    )
    mock_asset.extract_archive = AsyncMock(
        return_value=AssetExtractArchiveVO(
            artifact_path=FilePath("/tmp/a.zip"), destination=FilePath("/tmp/out"), success=True
        )
    )
    container.routing._asset = mock_asset

    await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "append_datablocks", "args": {"filepath": "/tmp/lib.blend", "item_names": ["Chair"]}},
    )
    vo = mock_asset.execute.call_args[0][0]
    assert isinstance(vo, AssetLibraryLinkRequestVO)
    assert vo.operation == "append"
    assert vo.link is False
    assert vo.item_names == ("Chair",)

    mock_asset.execute.reset_mock()
    await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "normalize_external_paths", "args": {"path_mode": "absolute"}},
    )
    vo = mock_asset.execute.call_args[0][0]
    assert isinstance(vo, AssetFilePackRequestVO)
    assert vo.operation == "normalize_paths"
    assert vo.path_mode == "absolute"

    mock_asset.execute.reset_mock()
    await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "create_catalog", "args": {"catalog_path": "Props/Chairs"}},
    )
    vo = mock_asset.execute.call_args[0][0]
    assert isinstance(vo, AssetCatalogRequestVO)
    assert vo.operation == "create"
    assert vo.catalog_path == "Props/Chairs"

    result = await container.routing.route_tool_call(
        ToolName("execute_command"),
        {
            "action": "extract_asset",
            "args": {
                "artifact_path": "/tmp/a.zip",
                "destination": "/tmp/out",
                "max_entries": 500,
                "max_extracted_size": 1024,
                "allow_symlinks": True,
            },
        },
    )
    assert result["success"] is True
    ext_vo = mock_asset.extract_archive.call_args[0][0]
    assert isinstance(ext_vo, AssetExtractArchiveVO)
    assert ext_vo.max_entries == 500
    assert ext_vo.max_extracted_size == 1024
    assert ext_vo.allow_symlinks is True


@pytest.mark.asyncio
async def test_mcp_routing_falls_back_to_dispatcher_when_asset_is_none() -> None:
    container = create_mcp_feature()
    dispatcher = MagicMock()
    dispatcher.execute_action = MagicMock(return_value={"status": "success", "result": {"scene": "demo"}})
    container.routing._asset = None
    container.routing._dispatcher = dispatcher

    result = await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "mark_asset", "args": {"datablock_type": "OBJECT", "name": "Cube"}},
    )
    assert result == {"status": "success", "result": {"scene": "demo"}}
    dispatcher.execute_action.assert_called_once()
