"""Unit tests for CliActionRouter asset management routing (FR-Asset-006..009)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from modules.asset.src.contract_asset_aggregate import IAssetAggregate
from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogStateVO,
    AssetFilePackStateVO,
    AssetImportBlenderVO,
    AssetLibraryLinkVO,
    AssetMetadataVO,
)
from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.shared.src.taxonomy_core_vo import (
    AssetCollectionName,
    AssetFormatHint,
    AssetName,
    DuplicatePolicy,
    FilePath,
    SuccessFlag,
)


def test_cli_router_requires_asset_container() -> None:
    router = CliActionRouter(launcher=MagicMock(), asset=None)
    with pytest.raises(RuntimeError, match="Asset container is not configured"):
        router.execute_action("mark_asset", {"datablock_type": "OBJECT", "name": "Cube"})


def test_cli_router_routes_fr006_to_009_to_asset_orchestrator() -> None:
    asset = MagicMock(spec=IAssetAggregate)
    asset.execute = AsyncMock(
        side_effect=[
            AssetMetadataVO(datablock_type="OBJECT", name="Cube", is_asset=True, success=SuccessFlag(True)),
            AssetCatalogStateVO(catalog_path="Props/Chairs", catalog_uuid="u-1", success=SuccessFlag(True)),
            AssetLibraryLinkVO(
                filepath=FilePath("/tmp/lib.blend"),
                category="objects",
                linked_names=("Chair",),
                success=SuccessFlag(True),
            ),
            AssetFilePackStateVO(operation="pack_all", packed_count=4, success=SuccessFlag(True)),
        ]
    )
    router = CliActionRouter(launcher=MagicMock(), asset=asset)

    r1 = router.execute_action("mark_asset", {"datablock_type": "OBJECT", "name": "Cube", "tags": ["prop"]})
    assert r1["is_asset"] is True

    r2 = router.execute_action("create_catalog", {"catalog_path": "Props/Chairs"})
    assert r2["catalog_uuid"] == "u-1"

    r3 = router.execute_action(
        "link_datablocks",
        {"filepath": "/tmp/lib.blend", "category": "objects", "item_names": ["Chair"]},
    )
    assert r3["linked_names"] == ("Chair",)

    r4 = router.execute_action("pack_all", {})
    assert r4["packed_count"] == 4
    assert asset.execute.await_count == 4


def test_cli_router_import_asset_and_all_management_actions() -> None:
    asset = MagicMock(spec=IAssetAggregate)
    asset.import_asset = AsyncMock(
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
    asset.execute = AsyncMock(
        return_value=AssetMetadataVO(datablock_type="OBJECT", name="Cube", is_asset=True, success=SuccessFlag(True))
    )
    router = CliActionRouter(launcher=MagicMock(), asset=asset)

    imported = router.execute_action(
        "import_asset",
        {
            "file_path": "/tmp/chair.glb",
            "asset_type": "model",
            "target_collection": "Props",
            "scale_normalization": True,
            "duplicate_policy": "skip",
            "format_hint": "GLB",
            "asset_name": "Chair",
        },
    )
    assert imported["success"] is True
    import_vo = asset.import_asset.call_args[0][0]
    assert isinstance(import_vo, AssetImportBlenderVO)
    assert import_vo.target_collection == AssetCollectionName("Props")
    assert import_vo.scale_normalization is True
    assert import_vo.duplicate_policy == DuplicatePolicy("skip")
    assert import_vo.format_hint == AssetFormatHint("GLB")
    assert import_vo.asset_name == AssetName("Chair")

    for action_name, params in (
        ("clear_asset", {"name": "Cube"}),
        ("add_asset_tag", {"name": "Cube", "tag": "wood"}),
        ("remove_asset_tag", {"name": "Cube", "tag": "wood"}),
        ("generate_asset_preview", {"name": "Cube"}),
        ("delete_catalog", {"catalog_uuid": "u-1"}),
        ("save_catalogs", {}),
        ("refresh_library", {}),
        ("install_bundle", {"bundle_path": "/tmp/b.zip"}),
        ("append_datablocks", {"filepath": "/tmp/lib.blend", "item_names": ["Chair"]}),
        ("list_libraries", {"limit": 10}),
        ("unpack_all", {"unpack_method": "USE_LOCAL"}),
        ("find_missing_files", {"target_directory": "/tmp/tex"}),
        ("normalize_external_paths", {"path_mode": "absolute"}),
    ):
        router.execute_action(action_name, params)
    assert asset.execute.await_count == 13
