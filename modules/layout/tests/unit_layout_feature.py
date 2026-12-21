"""Unit tests for modules/layout (FR-Layout-001..007) and CLI/MCP wiring."""

from __future__ import annotations

import json
import math
from typing import Any

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.layout.src import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    ILayoutAggregate,
    LayoutContainer,
    LayoutExecutionError,
    LayoutMutationVO,
    LayoutOrchestrator,
    ObjectDeletionRequestVO,
    ObjectInfoVO,
    SceneCleanupRequestVO,
    SceneCleanupVO,
    SceneInspectionRequestVO,
    SceneInspectionVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
    create_layout_container,
    create_layout_feature,
)
from modules.mcp.src.root_mcp_container import create_mcp_feature


class _FakeCodeExecutor:
    """In-memory fake ICodeExecutionProtocol capturing executed Blender Python."""

    def __init__(self, response: dict[str, Any] | None = None, error: Exception | None = None) -> None:
        self.calls: list[str] = []
        self._response = response or {}
        self._error = error

    async def execute_blender_code(self, request: object) -> dict[str, Any]:
        code = getattr(request, "code", str(request))
        self.calls.append(str(code))
        if self._error is not None:
            raise self._error
        return {"output": json.dumps(self._response)}


class _FakeEventEmitter:
    def __init__(self) -> None:
        self.events: list[object] = []

    async def emit(self, event: object) -> None:
        self.events.append(event)


@pytest.mark.asyncio
async def test_get_scene_info_and_bounds() -> None:
    executor = _FakeCodeExecutor(
        {
            "scene_name": "Scene",
            "unit_scale": 1.0,
            "unit_system": "METRIC",
            "total_object_count": 2,
            "objects": [{"name": "Cube", "type": "MESH", "location": [0.0, 0.0, 0.0]}],
            "collections": ["Collection"],
            "active_camera": "Camera",
        }
    )
    emitter = _FakeEventEmitter()
    agg = create_layout_feature(code_executor=executor, event_emitter=emitter)

    res = await agg.get_scene_info(SceneInspectionRequestVO(filter_type="MESH", limit=50))
    assert isinstance(res, SceneInspectionVO)
    assert res.scene_name == "Scene"
    assert res.total_object_count == 2
    assert res.active_camera == "Camera"
    assert len(emitter.events) == 1

    with pytest.raises(ValueError):
        await agg.get_scene_info(SceneInspectionRequestVO(limit=0))
    with pytest.raises(ValueError):
        await agg.get_scene_info(SceneInspectionRequestVO(limit=1001))


@pytest.mark.asyncio
async def test_get_object_info_and_validation() -> None:
    executor = _FakeCodeExecutor(
        {
            "name": "Cube",
            "object_type": "MESH",
            "location": [1.0, 2.0, 3.0],
            "rotation": [0.0, 0.0, 0.0],
            "scale": [1.0, 1.0, 1.0],
            "dimensions": [2.0, 2.0, 2.0],
            "world_matrix": [[1.0, 0.0, 0.0, 1.0]],
            "parent": "Empty",
            "collections": ["Props"],
            "visible": True,
        }
    )
    agg = create_layout_feature(code_executor=executor)

    info = await agg.get_object_info(SceneInspectionRequestVO(object_name="Cube"))
    assert isinstance(info, ObjectInfoVO)
    assert info.name == "Cube"
    assert info.location == (1.0, 2.0, 3.0)
    assert info.parent == "Empty"

    with pytest.raises(ValueError):
        await agg.get_object_info(SceneInspectionRequestVO(object_name=""))


@pytest.mark.asyncio
async def test_collection_hierarchy_and_cycle_rejection() -> None:
    executor = _FakeCodeExecutor({"changed": True, "target_name": "Props", "details": {}})
    agg = create_layout_feature(code_executor=executor)

    res = await agg.create_collection(CollectionHierarchyRequestVO(collection_name="Props"))
    assert isinstance(res, LayoutMutationVO)
    assert res.target_name == "Props"

    res_link = await agg.link_to_collection(
        CollectionHierarchyRequestVO(collection_name="Props", object_names=("Cube",))
    )
    assert res_link.changed is True

    res_parent = await agg.set_parent(CollectionHierarchyRequestVO(object_name="Cube", parent_object_name="Empty"))
    assert res_parent.changed is True

    res_vis = await agg.set_collection_visibility(
        CollectionHierarchyRequestVO(collection_name="Props", hide_viewport=True)
    )
    assert res_vis.changed is True

    with pytest.raises(ValueError):
        await agg.create_collection(CollectionHierarchyRequestVO(collection_name=""))
    with pytest.raises(ValueError):
        await agg.create_collection(CollectionHierarchyRequestVO(collection_name="x" * 129))
    with pytest.raises(ValueError):
        await agg.link_to_collection(CollectionHierarchyRequestVO(collection_name="Props", object_names=()))
    with pytest.raises(ValueError):
        await agg.set_parent(CollectionHierarchyRequestVO(object_name="Cube", parent_object_name="Cube"))


@pytest.mark.asyncio
async def test_place_asset_and_delete_object() -> None:
    executor = _FakeCodeExecutor({"changed": True, "target_name": "Chair_01", "details": {}})
    agg = create_layout_feature(code_executor=executor)

    placed = await agg.place_asset(
        AssetPlacementRequestVO(
            asset_ref="Chair",
            instance_name="Chair_01",
            collection_name="Furniture",
            location=(1.0, 2.0, 0.0),
            scale=(1.0, 1.0, 1.0),
        )
    )
    assert placed.target_name == "Chair_01"

    with pytest.raises(ValueError):
        await agg.place_asset(AssetPlacementRequestVO(asset_ref="Chair", location=(math.nan, 0.0, 0.0)))
    with pytest.raises(ValueError):
        await agg.place_asset(AssetPlacementRequestVO(asset_ref="Chair", scale=(1.0, 0.0, 1.0)))

    deleted = await agg.delete_object(ObjectDeletionRequestVO(object_name="Chair_01", purge_data=True))
    assert deleted.changed is True

    with pytest.raises(ValueError):
        await agg.delete_object(ObjectDeletionRequestVO(object_name=""))


@pytest.mark.asyncio
async def test_cleanup_scene_and_scopes() -> None:
    executor = _FakeCodeExecutor(
        {
            "scope": "ORPHANS",
            "dry_run": True,
            "removed_count": 0,
            "candidate_names": ["UnusedMesh"],
            "preserved_names": ["Camera"],
        }
    )
    agg = create_layout_feature(code_executor=executor)

    res = await agg.cleanup_scene(SceneCleanupRequestVO(scope="ORPHANS", dry_run=True))
    assert isinstance(res, SceneCleanupVO)
    assert res.dry_run is True
    assert res.candidate_names == ("UnusedMesh",)

    with pytest.raises(ValueError):
        await agg.cleanup_scene(SceneCleanupRequestVO(scope="INVALID_SCOPE"))


@pytest.mark.asyncio
async def test_workspace_and_viewport_operations() -> None:
    executor = _FakeCodeExecutor({"changed": True, "target_name": "Layout", "details": {}})
    agg = create_layout_feature(code_executor=executor)

    assert (await agg.set_workspace(WorkspaceLayoutRequestVO(workspace_name="Layout"))).changed
    assert (await agg.set_area_space(WorkspaceLayoutRequestVO(area_index=0, space_type="VIEW_3D"))).changed
    assert (
        await agg.split_area(WorkspaceLayoutRequestVO(area_index=0, split_direction="VERTICAL", split_factor=0.5))
    ).changed

    assert (await agg.set_viewport_shading(ViewportNavigationRequestVO(shading_mode="RENDERED"))).changed
    assert (await agg.frame_viewport(ViewportNavigationRequestVO(frame_target="Cube"))).changed
    assert (
        await agg.set_viewport_view(
            ViewportNavigationRequestVO(view_perspective="ORTHO", view_location=(0.0, 0.0, 0.0), view_distance=5.0)
        )
    ).changed

    with pytest.raises(ValueError):
        await agg.set_workspace(WorkspaceLayoutRequestVO(workspace_name="UnknownWS"))
    with pytest.raises(ValueError):
        await agg.set_area_space(WorkspaceLayoutRequestVO(space_type="INVALID_SPACE"))
    with pytest.raises(ValueError):
        await agg.split_area(WorkspaceLayoutRequestVO(split_direction="DIAGONAL"))
    with pytest.raises(ValueError):
        await agg.split_area(WorkspaceLayoutRequestVO(split_factor=0.95))
    with pytest.raises(ValueError):
        await agg.set_viewport_shading(ViewportNavigationRequestVO(shading_mode="GLOW"))
    with pytest.raises(ValueError):
        await agg.set_viewport_view(ViewportNavigationRequestVO(view_perspective="ISOMETRIC"))
    with pytest.raises(ValueError):
        await agg.set_viewport_view(ViewportNavigationRequestVO(view_distance=0.0))


@pytest.mark.asyncio
async def test_orchestrator_execute_dispatch_and_container_lifecycle() -> None:
    executor = _FakeCodeExecutor({"scene_name": "Main", "changed": True, "target_name": "X"})
    container = create_layout_container(code_executor=executor)
    assert isinstance(container, LayoutContainer)
    agg = container.aggregate
    assert isinstance(agg, LayoutOrchestrator)
    assert isinstance(agg, ILayoutAggregate)
    assert container.get_aggregate() is agg

    assert isinstance(await agg.execute(SceneInspectionRequestVO()), SceneInspectionVO)
    assert isinstance(await agg.execute(SceneInspectionRequestVO(object_name="Cube")), ObjectInfoVO)
    assert isinstance(await agg.execute(CollectionHierarchyRequestVO(collection_name="Props")), LayoutMutationVO)
    assert isinstance(await agg.execute(AssetPlacementRequestVO(asset_ref="Cube")), LayoutMutationVO)
    assert isinstance(await agg.execute(ObjectDeletionRequestVO(object_name="Cube")), LayoutMutationVO)
    assert isinstance(await agg.execute(SceneCleanupRequestVO(scope="ORPHANS")), SceneCleanupVO)
    assert isinstance(await agg.execute(WorkspaceLayoutRequestVO(workspace_name="Layout")), LayoutMutationVO)
    assert isinstance(await agg.execute(ViewportNavigationRequestVO(shading_mode="SOLID")), LayoutMutationVO)

    with pytest.raises(ValueError):
        await agg.execute("invalid")  # type: ignore[arg-type]

    container.shutdown()
    assert container.get_aggregate() is not agg


@pytest.mark.asyncio
async def test_executor_error_wrapping() -> None:
    failing = _FakeCodeExecutor(error=KeyError("boom"))
    agg = create_layout_feature(code_executor=failing)
    with pytest.raises(LayoutExecutionError):
        await agg.get_scene_info(SceneInspectionRequestVO())

    headless = _FakeCodeExecutor(error=RuntimeError("Headless Blender session has no active GUI window"))
    agg_headless = create_layout_feature(code_executor=headless)
    with pytest.raises(RuntimeError, match="Headless"):
        await agg_headless.set_workspace(WorkspaceLayoutRequestVO(workspace_name="Layout"))


def test_cli_action_router_and_mcp_container_wiring() -> None:
    executor = _FakeCodeExecutor(
        {
            "scene_name": "Scene",
            "changed": True,
            "target_name": "Cube",
            "scope": "ORPHANS",
            "dry_run": True,
            "removed_count": 0,
        }
    )
    layout = create_layout_feature(code_executor=executor)
    router = CliActionRouter(object(), layout=layout)

    scene_res = router.execute_action("get_scene_info", {"limit": 10})
    assert scene_res["scene_name"] == "Scene"

    place_res = router.execute_action("place_asset", {"asset_ref": "Cube", "location": [1.0, 2.0, 3.0]})
    assert place_res["changed"] is True

    delete_res = router.execute_action("delete_object", {"object_name": "Cube"})
    assert delete_res["changed"] is True

    cleanup_res = router.execute_action("cleanup_scene", {"scope": "ORPHANS", "dry_run": True})
    assert cleanup_res["dry_run"] is True

    ws_res = router.execute_action("set_workspace", {"workspace_name": "Layout"})
    assert ws_res["changed"] is True

    vp_res = router.execute_action("set_viewport_shading", {"shading_mode": "SOLID"})
    assert vp_res["changed"] is True

    mcp = create_mcp_feature()
    assert isinstance(mcp.layout, ILayoutAggregate)


def test_place_asset_non_linked_copies_object_and_data() -> None:
    from modules.layout.src.utility_layout_code_builder import build_place_asset_code

    code = str(build_place_asset_code(AssetPlacementRequestVO(asset_ref="Chair", linked=False)))
    assert "obj = src.copy()" in code
    assert "obj.data = src.data.copy()" in code

    linked_code = str(build_place_asset_code(AssetPlacementRequestVO(asset_ref="Chair", linked=True)))
    assert "obj = src.copy()" in linked_code


def test_frame_viewport_preserves_selection_and_honors_view_all() -> None:
    from modules.layout.src.utility_layout_code_builder import build_frame_viewport_code

    code_target = str(build_frame_viewport_code(ViewportNavigationRequestVO(frame_target="Chair", view_all=False)))
    assert "prev_selected" in code_target
    assert "prev_active" in code_target
    assert "finally:" in code_target
    assert "view_all = False" in code_target


def test_scene_info_detail_level_and_cleanup_force_validation() -> None:
    from modules.layout.src.taxonomy_layout_error import LayoutValidationError
    from modules.layout.src.utility_layout_code_builder import build_cleanup_scene_code, build_scene_info_code

    verbose_code = str(build_scene_info_code(SceneInspectionRequestVO(detail_level="verbose")))
    assert "verbose = True" in verbose_code

    with pytest.raises(LayoutValidationError, match="detail_level"):
        build_scene_info_code(SceneInspectionRequestVO(detail_level="invalid"))

    with pytest.raises(LayoutValidationError, match="force=True"):
        build_cleanup_scene_code(SceneCleanupRequestVO(scope="ALL_UNPROTECTED", dry_run=False, force=False))

    forced_code = str(
        build_cleanup_scene_code(SceneCleanupRequestVO(scope="ALL_UNPROTECTED", dry_run=False, force=True))
    )
    assert "scope = 'ALL_UNPROTECTED'" in forced_code


def test_cli_router_validates_required_layout_params() -> None:
    executor = _FakeCodeExecutor()
    layout = create_layout_feature(code_executor=executor)  # type: ignore[arg-type]
    router = CliActionRouter(object(), layout=layout)

    with pytest.raises(ValueError, match="get_object_info requires"):
        router.execute_action("get_object_info", {})
    with pytest.raises(ValueError, match="place_asset requires"):
        router.execute_action("place_asset", {})
    with pytest.raises(ValueError, match="delete_object requires"):
        router.execute_action("delete_object", {})
    with pytest.raises(ValueError, match="set_workspace requires"):
        router.execute_action("set_workspace", {})


def test_surface_run_command_preserves_error_message() -> None:
    from types import SimpleNamespace

    from modules.cli.src.surface_run_command import handle

    class _FailingDispatcher:
        def execute_action(self, _request: object) -> object:
            raise ValueError("get_object_info requires --object-name")

    result = handle(
        SimpleNamespace(action="get_object_info", params={}, confirm=False, force=False),
        dispatcher=_FailingDispatcher(),
    )
    assert result["success"] is False
    assert "get_object_info requires --object-name" in str(result["error"])
    assert result["category"] == "validation_error"
