"""Direct unit tests for LAYOUT_REQUEST_BUILDERS and dispatch-catalog drift.

Covers [Test] finding 1 (untested `utility_layout_param_builder` helpers),
[General] G-4 (MCP layout success path), and [Test] finding 3
(LAYOUT_REQUEST_BUILDERS / LAYOUT_ACTION_SCHEMAS key-drift structural test).
"""

from __future__ import annotations

from typing import Any

import pytest

from modules.layout.src import LayoutMutationVO, LayoutOrchestrator
from modules.layout.src.taxonomy_layout_vo import SceneCleanupVO
from modules.layout.src.utility_layout_param_builder import (
    LAYOUT_METHOD_NAMES,
    LAYOUT_REQUEST_BUILDERS,
    _clean_vec3,
    _cleanup_scope,
    build_cleanup_scene_request,
    build_create_collection_request,
    build_delete_object_request,
    build_frame_viewport_request,
    build_get_object_info_request,
    build_get_scene_info_request,
    build_link_to_collection_request,
    build_place_asset_request,
    build_set_area_space_request,
    build_set_collection_visibility_request,
    build_set_parent_request,
    build_set_viewport_shading_request,
    build_set_viewport_view_request,
    build_set_workspace_request,
    build_split_area_request,
)

# ---------------------------------------------------------------------------
# [Test] finding 1 — direct unit coverage of utility_layout_param_builder
# ---------------------------------------------------------------------------


def test_clean_vec3_accepts_valid_and_falls_back_on_bad_length() -> None:
    # 3-element sequences (list and tuple) are accepted and coerced to floats.
    assert _clean_vec3([1, 2, 3], (0.0, 0.0, 0.0)) == (1.0, 2.0, 3.0)
    assert _clean_vec3((1, 2, 3), (9.0, 9.0, 9.0)) == (1.0, 2.0, 3.0)
    # 2- or 4-element sequences are malformed: silently fall back to the default.
    assert _clean_vec3([1, 2], (0.0, 0.0, 0.0)) == (0.0, 0.0, 0.0)
    assert _clean_vec3([1, 2, 3, 4], (5.0, 5.0, 5.0)) == (5.0, 5.0, 5.0)
    # Non-sequence / None / non-numeric fall back to the default.
    assert _clean_vec3(None, (0.0, 0.0, 0.0)) == (0.0, 0.0, 0.0)
    assert _clean_vec3("not a vec", (1.0, 1.0, 1.0)) == (1.0, 1.0, 1.0)


def test_cleanup_scope_maps_known_modes_and_passes_through_unknown() -> None:
    # Explicit scope wins.
    assert _cleanup_scope({"scope": "ORPHANS"}) == "ORPHANS"
    # mode → canonical scope mapping.
    assert _cleanup_scope({"mode": "all"}) == "ALL_UNPROTECTED"
    assert _cleanup_scope({"mode": "objects"}) == "EMPTY_COLLECTIONS"
    assert _cleanup_scope({"mode": "meshes"}) == "ORPHANS"
    # Unknown mode is forwarded unchanged (the code builder rejects it later).
    assert _cleanup_scope({"mode": "all_unprotected"}) == "all_unprotected"
    # No scope and no mode → None (builder default applies).
    assert _cleanup_scope({}) is None


def test_required_param_validation_for_each_builder() -> None:
    with pytest.raises(ValueError, match="get_object_info requires"):
        build_get_object_info_request({})
    with pytest.raises(ValueError, match="create_collection requires"):
        build_create_collection_request({})
    with pytest.raises(ValueError, match="link_to_collection requires"):
        build_link_to_collection_request({})
    with pytest.raises(ValueError, match="set_parent requires"):
        build_set_parent_request({})
    with pytest.raises(ValueError, match="set_collection_visibility requires"):
        build_set_collection_visibility_request({})
    with pytest.raises(ValueError, match="place_asset requires"):
        build_place_asset_request({})
    with pytest.raises(ValueError, match="delete_object requires"):
        build_delete_object_request({})
    with pytest.raises(ValueError, match="set_workspace requires"):
        build_set_workspace_request({})
    with pytest.raises(ValueError, match="set_area_space requires"):
        build_set_area_space_request({})
    with pytest.raises(ValueError, match="set_viewport_shading requires"):
        build_set_viewport_shading_request({})


def test_builder_defaults_for_optional_params() -> None:
    req = build_get_scene_info_request({})
    assert req.detail_level == "standard"
    assert req.include_hidden is False

    req = build_cleanup_scene_request({})
    assert req.dry_run is True
    assert req.force is False

    req = build_place_asset_request({"asset_ref": "Cube"})
    assert req.location == (0.0, 0.0, 0.0)
    assert req.scale == (1.0, 1.0, 1.0)
    assert req.linked is False

    req = build_frame_viewport_request({})
    assert req.view_all is False
    assert req.frame_target is None

    req = build_set_viewport_view_request({})
    assert req.view_location is None
    assert req.view_distance is None

    req = build_split_area_request({})
    # WorkspaceLayoutRequestVO dataclass default applies when no params given.
    assert req.split_factor == 0.5

    req = build_set_area_space_request({"space_type": "VIEW_3D"})
    # WorkspaceLayoutRequestVO dataclass default for area_index applies.
    assert req.area_index == 0


# ---------------------------------------------------------------------------
# [Test] finding 3 / G-4 — structural drift between the three registries
# ---------------------------------------------------------------------------


def test_layout_dispatch_tables_are_in_sync() -> None:
    """LAYOUT_METHOD_NAMES aligns 1:1 with LAYOUT_REQUEST_BUILDERS, and every
    builder is registered in the dispatcher catalog.  A drift between the
    builder/method tables would surface only as a runtime KeyError at the
    CLI/MCP boundary, so pin structural alignment here.

    Note: LAYOUT_ACTION_SCHEMAS holds the 10 *unique* layout actions used for
    dispatcher schema registration; the 5 consolidated legacy actions
    (get_scene_info, get_object_info, place_asset, delete_object,
    cleanup_scene) are also routed via the layout surface through
    LAYOUT_METHOD_NAMES but are registered under their legacy
    `scene`/`object`/`asset` owner namespaces in the catalog until
    PR 17 legacy-key removal.  The drift test therefore asserts that every
    LAYOUT_METHOD_NAMES entry is either in the layout schema catalog or is
    one of the 5 consolidated legacy actions — not that the two sets are
    equal (which would be wrong given this split)."""
    builders = set(LAYOUT_REQUEST_BUILDERS)
    methods = set(LAYOUT_METHOD_NAMES)
    # 1. Builder and method tables must match exactly.
    assert builders == methods, (
        f"LAYOUT_METHOD_NAMES and LAYOUT_REQUEST_BUILDERS drifted: "
        f"only-in-builders={builders - methods}, only-in-methods={methods - builders}"
    )
    # 2. Every builder's action name must be registered in the dispatcher
    #    catalog under *some* owner (layout, scene, object, or asset).
    #    Fetch the full flattened catalog to check cross-owner coverage.
    from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS

    flattened: set[str] = set()
    for _owner, actions in DISPATCHER_ACTION_SCHEMAS.items():
        flattened.update(actions.keys())
    missing = builders - flattened
    assert not missing, f"LAYOUT_REQUEST_BUILDERS actions missing from dispatcher catalog: {missing}"


def test_layout_method_names_are_real_orchestrator_methods() -> None:
    """Every LAYOUT_METHOD_NAMES entry resolves to a concrete orchestrator method."""
    for action, method_name in LAYOUT_METHOD_NAMES.items():
        assert callable(getattr(LayoutOrchestrator, method_name, None)), (
            f"layout orchestrator missing method {method_name} for action {action}"
        )


# ---------------------------------------------------------------------------
# G-4 — MCP layout success path
# ---------------------------------------------------------------------------


class _FakeLayoutAggregate:
    """Minimal ILayoutAggregate stand-in returning known VOs per method."""

    async def get_scene_info(self, _request: object) -> object:
        from modules.layout.src.taxonomy_layout_vo import SceneInspectionVO

        return SceneInspectionVO(scene_name="Main", total_object_count=1)

    async def get_object_info(self, _request: object) -> object:
        from modules.layout.src.taxonomy_layout_vo import ObjectInfoVO

        return ObjectInfoVO(name="Cube")

    async def create_collection(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "collection_name", ""))

    async def link_to_collection(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "collection_name", ""))

    async def set_parent(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "object_name", ""))

    async def set_collection_visibility(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "collection_name", ""))

    async def place_asset(self, request: object) -> object:
        return LayoutMutationVO(
            changed=True,
            target_name=getattr(request, "instance_name", None) or getattr(request, "asset_ref", ""),
        )

    async def delete_object(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "object_name", ""))

    async def cleanup_scene(self, request: object) -> object:
        return SceneCleanupVO(
            scope=getattr(request, "scope", None) or "ORPHANS",
            dry_run=bool(getattr(request, "dry_run", True)),
        )

    async def set_workspace(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "workspace_name", ""))

    async def set_area_space(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "space_type", ""))

    async def split_area(self, _request: object) -> object:
        return LayoutMutationVO(changed=True, target_name="split")

    async def set_viewport_shading(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "shading_mode", ""))

    async def frame_viewport(self, request: object) -> object:
        return LayoutMutationVO(changed=True, target_name=getattr(request, "frame_target", None) or "all")

    async def set_viewport_view(self, _request: object) -> object:
        return LayoutMutationVO(changed=True, target_name="view")

    async def execute(self, request: Any) -> Any:  # pragma: no cover — not used by the test
        raise NotImplementedError


def test_mcp_routes_layout_action_success_envelope() -> None:
    """G-4: the success branch of _route_layout_action converts the returned
    LayoutMutationVO via asdict() and wraps it in
    UnifiedResultEnvelopeVO.success_envelope with the expected data/metadata."""
    import asyncio

    from modules.mcp.src.root_mcp_container import create_mcp_feature
    from modules.mcp.src.taxonomy_mcp_vo import ToolName

    mcp = create_mcp_feature()
    # Swap in the fake aggregate so no real code executor is required.
    mcp.routing._layout = _FakeLayoutAggregate()  # type: ignore[assignment]

    envelope = asyncio.run(
        mcp.routing.route_tool_call(
            ToolName("execute_command"),
            {"action": "create_collection", "args": {"collection_name": "Props"}},
        )
    )
    assert envelope.success is True
    assert envelope.data is not None
    assert envelope.data.get("target_name") == "Props"
    assert envelope.data.get("changed") is True
    # Metadata carries the owning-feature reference pinned by the success path.
    assert envelope.metadata.get("owning_feature_ref") == "layout"
    assert envelope.metadata.get("action_name") == "create_collection"
