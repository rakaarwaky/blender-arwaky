"""Unit tests for CliActionRouter asset management routing (FR-Asset-006..009)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogStateVO,
    AssetFilePackStateVO,
    AssetLibraryLinkVO,
    AssetMetadataVO,
)
from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.shared.src.taxonomy_core_vo import FilePath, SuccessFlag


def test_cli_router_requires_asset_container() -> None:
    router = CliActionRouter(launcher=MagicMock(), asset=None)
    with pytest.raises(RuntimeError, match="Asset container is not configured"):
        router.execute_action("mark_asset", {"datablock_type": "OBJECT", "name": "Cube"})


def test_cli_router_routes_fr006_to_009_to_asset_orchestrator() -> None:
    asset = MagicMock()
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
