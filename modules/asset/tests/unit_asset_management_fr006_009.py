"""Unit tests for FR-Asset-006..009: marking, catalog, library link, and file packing."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from modules.asset.src.agent_asset_orchestrator import AssetOrchestrator
from modules.asset.src.capabilities_asset_catalog import AssetCatalogCapability
from modules.asset.src.capabilities_asset_file_packing import AssetFilePackingCapability
from modules.asset.src.capabilities_asset_library_link import AssetLibraryLinkCapability
from modules.asset.src.capabilities_asset_marking import AssetMarkingCapability
from modules.asset.src.contract_asset_protocol import IAssetSearchProtocol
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
    payload = {"success": True, "message": "ok"} if response is None else response
    gw.execute_command = AsyncMock(return_value=payload)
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


@pytest.mark.asyncio
async def test_build_asset_management_request_unsupported_action_raises() -> None:
    from modules.asset.src.utility_asset_shared_resolver import build_asset_management_request

    with pytest.raises(ValueError, match=r"Unsupported asset action: unknown_action"):
        build_asset_management_request("unknown_action", {})


@pytest.mark.asyncio
async def test_create_catalog_rejects_empty_or_oversized_path() -> None:
    cap = AssetCatalogCapability(gateway_client=_make_gateway())
    with pytest.raises(ValueError, match="Catalog path must be"):
        await cap.create_catalog(AssetCatalogRequestVO(operation="create", catalog_path=""))
    with pytest.raises(ValueError, match=r"Catalog path must be 1\.\."):
        await cap.create_catalog(AssetCatalogRequestVO(operation="create", catalog_path="A" * 257))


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
        search_capability=MagicMock(spec=IAssetSearchProtocol),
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

    bare_orch = AssetOrchestrator(search_capability=MagicMock(spec=IAssetSearchProtocol))
    with pytest.raises(ValidationError, match="not configured"):
        await bare_orch.mark_asset(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube"))


@pytest.mark.asyncio
async def test_container_wires_all_four_management_capabilities() -> None:
    gw = _make_gateway({"success": True, "is_asset": True})
    sec = MagicMock()
    sec.validate_path = AsyncMock(return_value=PathValidationVO(allowed=True))
    container = create_asset_container(gateway_client=gw, security_validator=sec)
    orch = container.get_orchestrator()

    assert (await orch.execute(AssetMarkRequestVO(datablock_type="OBJECT", name="Suzanne", operation="mark"))).success
    assert (
        await orch.execute(AssetCatalogRequestVO(operation="install_bundle", bundle_path=FilePath("/tmp/b.zip")))
    ).success
    assert (
        await orch.execute(
            AssetLibraryLinkRequestVO(
                operation="link",
                filepath=FilePath("/tmp/lib.blend"),
                category="objects",
                item_names=("Chair",),
            )
        )
    ).success
    assert (
        await orch.execute(
            AssetFilePackRequestVO(operation="find_missing_files", target_directory=FilePath("/tmp/assets"))
        )
    ).success
    assert sec.validate_path.await_count == 3


@pytest.mark.asyncio
async def test_orchestrator_dispatches_all_operations_guards_and_telemetry(monkeypatch: pytest.MonkeyPatch) -> None:
    emitted: list[str] = []
    monkeypatch.setattr(
        "modules.asset.src.agent_asset_orchestrator.emit_asset_event",
        lambda event_name, **_kwargs: emitted.append(event_name),
    )

    gw = _make_gateway({"success": True, "is_asset": True})
    orch = AssetOrchestrator(
        search_capability=MagicMock(spec=IAssetSearchProtocol),
        marking_capability=AssetMarkingCapability(gateway_client=gw),
        catalog_capability=AssetCatalogCapability(gateway_client=gw),
        library_link_capability=AssetLibraryLinkCapability(gateway_client=gw),
        file_packing_capability=AssetFilePackingCapability(gateway_client=gw),
    )

    for op in ("mark", "clear", "tag_add", "tag_remove", "screenshot_preview"):
        await orch.execute(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", operation=op, tag="prop"))
    for op, kwargs in (
        ("create", {"catalog_path": "Props/Chairs"}),
        ("delete", {"catalog_uuid": "uuid-1"}),
        ("save", {}),
        ("refresh", {"library_name": "Default"}),
        ("install_bundle", {"bundle_path": FilePath("/tmp/bundle.zip")}),
    ):
        await orch.execute(AssetCatalogRequestVO(operation=op, **kwargs))
    for op, kwargs in (
        ("link", {"filepath": FilePath("/tmp/a.blend"), "item_names": ("Cube",)}),
        ("append", {"filepath": FilePath("/tmp/a.blend"), "item_names": ("Cube",), "link": False}),
        ("list_libraries", {}),
    ):
        await orch.execute(AssetLibraryLinkRequestVO(operation=op, **kwargs))
    for op, kwargs in (
        ("pack_all", {}),
        ("pack_libraries", {}),
        ("unpack_all", {}),
        ("unpack_item", {"item_id": "img_1"}),
        ("unpack_libraries", {}),
        ("find_missing_files", {"target_directory": FilePath("/tmp/tex")}),
        ("normalize_paths", {"path_mode": "absolute"}),
    ):
        await orch.execute(AssetFilePackRequestVO(operation=op, **kwargs))

    assert "asset_marked" in emitted
    assert "asset_cleared" in emitted
    assert "asset_tag_added" in emitted
    assert "asset_tag_removed" in emitted
    assert "asset_preview_generated" in emitted
    assert "asset_catalog_updated" in emitted
    assert "library_refreshed" in emitted
    assert "asset_library_linked" in emitted
    assert "asset_files_packed" in emitted
    assert "files_unpacked" in emitted
    assert "missing_files_checked" in emitted
    assert "external_paths_normalized" in emitted

    # Suppress telemetry when gateway is unavailable (success=False)
    emitted.clear()
    unavail_orch = AssetOrchestrator(
        search_capability=MagicMock(spec=IAssetSearchProtocol),
        marking_capability=AssetMarkingCapability(gateway_client=None),
    )
    res_unavail = await unavail_orch.execute(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", operation="mark"))
    assert res_unavail.success is False
    assert emitted == []

    # Invalid operations & unknown request type
    with pytest.raises(ValidationError, match="Unknown asset operation request"):
        await orch.execute(object())
    with pytest.raises(ValidationError, match="Unknown asset marking operation"):
        await orch.execute(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", operation="bad"))
    with pytest.raises(ValidationError, match="Unknown asset catalog operation"):
        await orch.execute(AssetCatalogRequestVO(operation="bad"))
    with pytest.raises(ValidationError, match="Unknown library link operation"):
        await orch.execute(AssetLibraryLinkRequestVO(operation="bad"))
    with pytest.raises(ValidationError, match="Unknown file packing operation"):
        await orch.execute(AssetFilePackRequestVO(operation="bad"))

    # Missing capability guards for all four
    bare = AssetOrchestrator(search_capability=MagicMock(spec=IAssetSearchProtocol))
    with pytest.raises(ValidationError, match="catalog capability"):
        await bare.create_catalog(AssetCatalogRequestVO(operation="create", catalog_path="A"))
    with pytest.raises(ValidationError, match="library link capability"):
        await bare.list_libraries(AssetLibraryLinkRequestVO())
    with pytest.raises(ValidationError, match="file packing capability"):
        await bare.pack_all(AssetFilePackRequestVO())


@pytest.mark.asyncio
async def test_capabilities_and_resolver_edge_cases() -> None:
    # clear_asset defaults is_asset=False when omitted
    gw_empty = _make_gateway({})
    mark_cap = AssetMarkingCapability(gateway_client=gw_empty)
    cleared = await mark_cap.clear_asset(AssetMarkRequestVO(datablock_type="object", name="Cube"))
    assert cleared.is_asset is False
    with pytest.raises(ValueError, match="Invalid tag name"):
        await mark_cap.mark_asset(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", tags=("   ",)))

    # Catalog validation & unavailable fallback
    cat_unavail = AssetCatalogCapability(gateway_client=None)
    cat_res = await cat_unavail.save_catalogs(AssetCatalogRequestVO(operation="save"))
    assert cat_res.error == "gateway_unavailable"
    with pytest.raises(ValueError, match="Bundle path is required"):
        await cat_unavail.install_bundle(AssetCatalogRequestVO(operation="install_bundle"))

    # Library link validation & unavailable fallback
    lib_unavail = AssetLibraryLinkCapability(gateway_client=None)
    lib_res = await lib_unavail.list_libraries(AssetLibraryLinkRequestVO())
    assert lib_res.error == "gateway_unavailable"
    with pytest.raises(ValueError, match="limit must be"):
        await lib_unavail.list_libraries(AssetLibraryLinkRequestVO(limit=ResultLimit(1001)))
    with pytest.raises(ValueError, match="item_names must contain"):
        await lib_unavail.link_datablocks(AssetLibraryLinkRequestVO(filepath=FilePath("/tmp/a.blend"), item_names=()))
    with pytest.raises(ValueError, match="cannot contain empty entries"):
        await lib_unavail.link_datablocks(
            AssetLibraryLinkRequestVO(filepath=FilePath("/tmp/a.blend"), item_names=("   ",))
        )

    # Resolver error classification
    gw_val_err = _make_gateway({"status": "error", "error_type": "validation", "message": "bad input"})
    with pytest.raises(ValueError, match="bad input"):
        await AssetCatalogCapability(gateway_client=gw_val_err).save_catalogs(AssetCatalogRequestVO(operation="save"))

    gw_rt_err = _make_gateway({"status": "error", "message": "socket disconnected"})
    with pytest.raises(RuntimeError, match="socket disconnected"):
        await AssetCatalogCapability(gateway_client=gw_rt_err).save_catalogs(AssetCatalogRequestVO(operation="save"))

    gw_direct_val = MagicMock()
    gw_direct_val.execute_command = AsyncMock(side_effect=ValueError("direct value error"))
    with pytest.raises(ValueError, match="direct value error"):
        await AssetCatalogCapability(gateway_client=gw_direct_val).save_catalogs(
            AssetCatalogRequestVO(operation="save")
        )


@pytest.mark.asyncio
async def test_packing_sub_operations_preserved_and_unpack_item_validated() -> None:
    gw = _make_gateway({"success": True, "packed_count": 1})
    cap = AssetFilePackingCapability(gateway_client=gw)
    res_lib = await cap.pack_all(AssetFilePackRequestVO(operation="pack_libraries"))
    assert res_lib.operation == "pack_libraries"
    assert gw.execute_command.call_args[0][0]["type"] == "pack_libraries"

    res_unpack_item = await cap.unpack_all(AssetFilePackRequestVO(operation="unpack_item", item_id="tex_01"))
    assert res_unpack_item.operation == "unpack_item"
    assert gw.execute_command.call_args[0][0]["type"] == "unpack_item"

    with pytest.raises(ValueError, match="item_id is required"):
        await cap.unpack_all(AssetFilePackRequestVO(operation="unpack_item"))


@pytest.mark.asyncio
async def test_packing_request_operation_never_overrides_called_method_type() -> None:
    gw = _make_gateway({"success": True, "packed_count": 1})
    cap = AssetFilePackingCapability(gateway_client=gw)

    # Default VO (operation="pack_all") through non-pack methods must send that method's type
    res_missing = await cap.find_missing_files(AssetFilePackRequestVO(target_directory=FilePath("/tmp/tex")))
    assert gw.execute_command.call_args[0][0]["type"] == "find_missing_files"
    assert res_missing.operation == "find_missing_files"

    gw.reset_mock()
    res_norm = await cap.normalize_external_paths(AssetFilePackRequestVO(path_mode="absolute"))
    assert gw.execute_command.call_args[0][0]["type"] == "normalize_external_paths"
    assert res_norm.operation == "normalize_external_paths"

    gw.reset_mock()
    res_unpack = await cap.unpack_all(AssetFilePackRequestVO(unpack_method="WRITE_LOCAL"))
    assert gw.execute_command.call_args[0][0]["type"] == "unpack_all"
    assert res_unpack.operation == "unpack_all"

    # Mis-set request.operation in the opposite family must not leak across methods
    gw.reset_mock()
    res_mismatched = await cap.unpack_all(AssetFilePackRequestVO(operation="pack_all", unpack_method="WRITE_LOCAL"))
    assert gw.execute_command.call_args[0][0]["type"] == "unpack_all"
    assert res_mismatched.operation == "unpack_all"

    gw.reset_mock()
    res_mismatched_pack = await cap.pack_all(AssetFilePackRequestVO(operation="unpack_all"))
    assert gw.execute_command.call_args[0][0]["type"] == "pack_all"
    assert res_mismatched_pack.operation == "pack_all"

    # Same-family refinement still works
    gw.reset_mock()
    res_refined = await cap.pack_all(AssetFilePackRequestVO(operation="pack_libraries"))
    assert gw.execute_command.call_args[0][0]["type"] == "pack_libraries"
    assert res_refined.operation == "pack_libraries"

    # find_missing_files/normalize_external_paths validate even when request.operation says otherwise
    with pytest.raises(ValueError, match="target_directory is required"):
        await cap.find_missing_files(AssetFilePackRequestVO(operation="pack_all"))
    with pytest.raises(ValueError, match="Invalid path mode"):
        await cap.normalize_external_paths(AssetFilePackRequestVO(operation="pack_all", path_mode="bad"))


@pytest.mark.asyncio
async def test_append_datablocks_defaults_link_false_when_gateway_omits_link() -> None:
    gw = _make_gateway({"success": True, "linked_names": ["Hero"]})
    cap = AssetLibraryLinkCapability(gateway_client=gw)
    # link=False explicitly passed — result must stay link=False
    req = AssetLibraryLinkRequestVO(
        filepath=FilePath("/tmp/hero.blend"),
        category="objects",
        item_names=("Hero",),
        link=False,
    )
    res = await cap.append_datablocks(req)
    assert res.link is False
    sent = gw.execute_command.call_args[0][0]
    assert sent["link"] is False
    assert sent["type"] == "append_datablocks"

    # With the VO default (link=True), append must still send link=False
    gw_default = _make_gateway({"success": True, "linked_names": ["Hero"]})
    cap_default = AssetLibraryLinkCapability(gateway_client=gw_default)
    res_default = await cap_default.append_datablocks(
        AssetLibraryLinkRequestVO(filepath=FilePath("/tmp/hero.blend"), category="objects", item_names=("Hero",))
    )
    assert res_default.link is False
    assert gw_default.execute_command.call_args[0][0]["link"] is False

    # Link keeps link=True even when the VO field says otherwise (operation-derived)
    gw_link = _make_gateway({"success": True, "linked_names": ["Hero"]})
    cap_link = AssetLibraryLinkCapability(gateway_client=gw_link)
    res_link = await cap_link.link_datablocks(
        AssetLibraryLinkRequestVO(
            filepath=FilePath("/tmp/hero.blend"), category="objects", item_names=("Hero",), link=False
        )
    )
    assert res_link.link is True
    assert gw_link.execute_command.call_args[0][0]["link"] is True


@pytest.mark.asyncio
async def test_library_link_category_normalized_and_link_derived() -> None:
    gw = _make_gateway({"success": True, "linked_names": ["Chair"]})
    cap = AssetLibraryLinkCapability(gateway_client=gw)
    res = await cap.append_datablocks(
        AssetLibraryLinkRequestVO(
            filepath=FilePath("/tmp/props.blend"),
            category=" Objects ",
            item_names=("Chair",),
        )
    )
    assert res.category == "objects"
    sent = gw.execute_command.call_args[0][0]
    assert sent["category"] == "objects"
    assert sent["type"] == "append_datablocks"


@pytest.mark.asyncio
async def test_add_asset_tag_accepts_tags_tuple_fallback() -> None:
    gw = _make_gateway({"success": True, "is_asset": True, "tags": ["prop"]})
    cap = AssetMarkingCapability(gateway_client=gw)
    res = await cap.add_asset_tag(AssetMarkRequestVO(datablock_type="OBJECT", name="Cube", tags=("prop",)))
    assert res.success is True
    assert gw.execute_command.call_args[0][0]["tag"] == "prop"
