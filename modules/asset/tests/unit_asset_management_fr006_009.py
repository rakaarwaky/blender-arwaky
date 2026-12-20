"""Unit tests for FR-Asset-006..009: marking, catalog, library link, and file packing."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from modules.asset.src.agent_asset_orchestrator import AssetOrchestrator
from modules.asset.src.capabilities_asset_catalog import AssetCatalogCapability
from modules.asset.src.capabilities_asset_file_packing import AssetFilePackingCapability
from modules.asset.src.capabilities_asset_library_link import AssetLibraryLinkCapability
from modules.asset.src.capabilities_asset_marking import AssetMarkingCapability
from modules.asset.src.root_asset_container import create_asset_container
from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogRequestVO,
    AssetFilePackRequestVO,
    AssetLibraryLinkRequestVO,
    AssetMarkRequestVO,
)
from modules.security.src.taxonomy_security_vo import PathValidationVO
from modules.shared.src.taxonomy_core_vo import FilePath, ResultLimit
from modules.shared.src.taxonomy_domain_error import ValidationError


def _make_gateway(response: dict[str, object] | None = None) -> MagicMock:
    gw = MagicMock()
    gw.execute_command = AsyncMock(return_value=response or {"success": True, "message": "ok"})
    return gw


def _make_security(allowed: bool = True, reason: str = "blocked") -> MagicMock:
    sec = MagicMock()
    sec.validate_path = AsyncMock(
        return_value=PathValidationVO(
            target_path="/tmp/test",
            allowed=allowed,
            denial_reason=None if allowed else reason,
        )
    )
    return sec


# ─── FR-Asset-006: Asset Marking ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_mark_asset_success_and_gateway_command() -> None:
    gw = _make_gateway(
        {
            "success": True,
            "is_asset": True,
            "tags": ["chair", "wood"],
            "author": "Alice",
            "preview_available": True,
            "message": "Marked",
        }
    )
    cap = AssetMarkingCapability(gateway_client=gw)
    req = AssetMarkRequestVO(
        datablock_type="OBJECT",
        name="Chair_01",
        operation="mark",
        tags=("chair", "wood"),
        author="Alice",
        preview=True,
    )
    res = await cap.mark_asset(req)
    assert res.success is True
    assert res.is_asset is True
    assert res.tags == ("chair", "wood")
    assert res.author == "Alice"
    assert res.preview_available is True
    gw.execute_command.assert_awaited_once()
    assert gw.execute_command.call_args.args[0]["type"] == "mark_asset"


@pytest.mark.asyncio
async def test_mark_asset_validation_errors() -> None:
    cap = AssetMarkingCapability(gateway_client=_make_gateway())
    with pytest.raises(ValueError, match="Invalid datablock type"):
        await cap.mark_asset(AssetMarkRequestVO(datablock_type="INVALID", name="Cube"))
    with pytest.raises(ValueError, match="Target data-block name is required"):
        await cap.mark_asset(AssetMarkRequestVO(datablock_type="OBJECT", name="   "))
    with pytest.raises(ValueError, match="Invalid tag name"):
        await cap.add_asset_tag(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", tag=""))
    with pytest.raises(ValueError, match="Maximum"):
        await cap.mark_asset(
            AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", tags=tuple(f"t{i}" for i in range(65)))
        )


@pytest.mark.asyncio
async def test_marking_gateway_unavailable_and_errors() -> None:
    cap_none = AssetMarkingCapability(gateway_client=None)
    res = await cap_none.clear_asset(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube"))
    assert res.success is False
    assert res.error == "gateway_unavailable"

    gw_missing = _make_gateway({"status": "error", "message": "Object not found"})
    cap_err = AssetMarkingCapability(gateway_client=gw_missing)
    with pytest.raises(ValueError, match="not found"):
        await cap_err.generate_asset_preview(AssetMarkRequestVO(datablock_type="OBJECT", name="Missing"))

    gw_fail = MagicMock()
    gw_fail.execute_command = AsyncMock(side_effect=ConnectionError("socket closed"))
    cap_fail = AssetMarkingCapability(gateway_client=gw_fail)
    with pytest.raises(RuntimeError, match="Gateway operation failed"):
        await cap_fail.remove_asset_tag(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", tag="old"))


# ─── FR-Asset-007: Asset Catalog ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_catalog_operations_and_validation() -> None:
    gw = _make_gateway(
        {
            "success": True,
            "catalog_path": "Props/Furniture",
            "catalog_uuid": "uuid-1234",
            "catalogs": [{"path": "Props/Furniture", "uuid": "uuid-1234"}],
            "libraries": ["User Library"],
            "saved": True,
        }
    )
    sec = _make_security(allowed=True)
    cap = AssetCatalogCapability(gateway_client=gw, security_validator=sec)

    created = await cap.create_catalog(AssetCatalogRequestVO(operation="create", catalog_path="Props/Furniture"))
    assert created.success is True
    assert created.catalog_uuid == "uuid-1234"
    assert created.catalogs == ({"path": "Props/Furniture", "uuid": "uuid-1234"},)

    saved = await cap.save_catalogs(AssetCatalogRequestVO(operation="save"))
    assert saved.saved is True

    installed = await cap.install_bundle(
        AssetCatalogRequestVO(operation="install_bundle", bundle_path=FilePath("/tmp/bundle.zip"))
    )
    assert installed.success is True
    sec.validate_path.assert_awaited_once()

    with pytest.raises(ValueError, match="Invalid catalog path"):
        await cap.create_catalog(AssetCatalogRequestVO(operation="create", catalog_path="../escape"))
    with pytest.raises(ValueError, match="empty segment"):
        await cap.create_catalog(AssetCatalogRequestVO(operation="create", catalog_path="Props//Chair"))
    with pytest.raises(ValueError, match="Catalog UUID is required"):
        await cap.delete_catalog(AssetCatalogRequestVO(operation="delete", catalog_uuid=""))


@pytest.mark.asyncio
async def test_catalog_install_bundle_rejected_by_security() -> None:
    cap = AssetCatalogCapability(gateway_client=_make_gateway(), security_validator=_make_security(allowed=False))
    with pytest.raises(ValueError, match="blocked"):
        await cap.install_bundle(AssetCatalogRequestVO(operation="install_bundle", bundle_path=FilePath("/etc/passwd")))


# ─── FR-Asset-008: Library Link ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_library_link_and_append() -> None:
    gw = _make_gateway(
        {
            "success": True,
            "linked_names": ["ChairMesh"],
            "libraries": [{"name": "props.blend", "path": "/tmp/props.blend"}],
            "link": True,
        }
    )
    sec = _make_security(allowed=True)
    cap = AssetLibraryLinkCapability(gateway_client=gw, security_validator=sec)

    linked = await cap.link_datablocks(
        AssetLibraryLinkRequestVO(
            filepath=FilePath("/tmp/props.blend"),
            category="objects",
            item_names=("ChairMesh",),
            operation="link",
        )
    )
    assert linked.success is True
    assert linked.linked_names == ("ChairMesh",)

    listed = await cap.list_libraries(
        AssetLibraryLinkRequestVO(filepath=FilePath(""), operation="list_libraries", limit=ResultLimit(10))
    )
    assert listed.libraries == ({"name": "props.blend", "path": "/tmp/props.blend"},)

    with pytest.raises(ValueError, match=r"Valid \.blend filepath"):
        await cap.append_datablocks(
            AssetLibraryLinkRequestVO(filepath=FilePath("/tmp/not_blend.txt"), category="Object", item_names=("A",))
        )
    with pytest.raises(ValueError, match="Invalid category"):
        await cap.link_datablocks(
            AssetLibraryLinkRequestVO(filepath=FilePath("/tmp/a.blend"), category="BadCat", item_names=("A",))
        )
    with pytest.raises(ValueError, match="limit must be"):
        await cap.list_libraries(
            AssetLibraryLinkRequestVO(filepath=FilePath(""), operation="list_libraries", limit=ResultLimit(0))
        )


# ─── FR-Asset-009: File Packing ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_file_packing_operations_and_validation() -> None:
    gw = _make_gateway(
        {
            "success": True,
            "packed_count": 3,
            "unpacked_paths": ["/tmp/tex/albedo.png"],
            "resolved_files": ["/tmp/tex/albedo.png"],
            "missing_files": [],
        }
    )
    sec = _make_security(allowed=True)
    cap = AssetFilePackingCapability(gateway_client=gw, security_validator=sec)

    packed = await cap.pack_all(AssetFilePackRequestVO(operation="pack_all"))
    assert packed.success is True
    assert packed.packed_count == 3

    unpacked = await cap.unpack_all(
        AssetFilePackRequestVO(
            operation="unpack_all",
            unpack_method="WRITE_LOCAL",
            target_directory=FilePath("/tmp/tex"),
        )
    )
    assert unpacked.unpacked_paths == ("/tmp/tex/albedo.png",)

    found = await cap.find_missing_files(
        AssetFilePackRequestVO(operation="find_missing_files", target_directory=FilePath("/tmp/tex"))
    )
    assert found.resolved_files == ("/tmp/tex/albedo.png",)

    norm = await cap.normalize_external_paths(AssetFilePackRequestVO(operation="normalize_paths", path_mode="relative"))
    assert norm.success is True

    with pytest.raises(ValueError, match="Invalid unpack method"):
        await cap.unpack_all(AssetFilePackRequestVO(operation="unpack_all", unpack_method="BAD"))
    with pytest.raises(ValueError, match="target_directory is required"):
        await cap.find_missing_files(AssetFilePackRequestVO(operation="find_missing_files"))
    with pytest.raises(ValueError, match="Invalid path mode"):
        await cap.normalize_external_paths(AssetFilePackRequestVO(operation="normalize_paths", path_mode="bad"))


# ─── Orchestrator & Container Wiring ─────────────────────────────────────────


@pytest.mark.asyncio
async def test_orchestrator_execute_dispatches_fr006_to_009() -> None:
    gw = _make_gateway({"success": True, "is_asset": True, "packed_count": 2})
    orch = AssetOrchestrator(
        search_capability=MagicMock(),
        marking_capability=AssetMarkingCapability(gateway_client=gw),
        catalog_capability=AssetCatalogCapability(gateway_client=gw),
        library_link_capability=AssetLibraryLinkCapability(gateway_client=gw),
        file_packing_capability=AssetFilePackingCapability(gateway_client=gw),
    )

    m_res = await orch.execute(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", operation="mark"))
    assert m_res.success is True

    c_res = await orch.execute(AssetCatalogRequestVO(operation="create", catalog_path="Chars/Hero"))
    assert c_res.success is True

    l_res = await orch.execute(
        AssetLibraryLinkRequestVO(filepath=FilePath("/tmp/hero.blend"), category="objects", item_names=("Hero",))
    )
    assert l_res.success is True

    p_res = await orch.execute(AssetFilePackRequestVO(operation="pack_all"))
    assert p_res.success is True

    bare_orch = AssetOrchestrator(search_capability=MagicMock())
    with pytest.raises(ValidationError, match="not configured"):
        await bare_orch.mark_asset(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube"))


@pytest.mark.asyncio
async def test_container_wires_all_four_management_capabilities() -> None:
    gw = _make_gateway({"success": True, "is_asset": True})
    container = create_asset_container(gateway_client=gw)
    orch = container.get_orchestrator()
    res = await orch.execute(AssetMarkRequestVO(datablock_type="OBJECT", name="Suzanne", operation="mark"))
    assert res.success is True
