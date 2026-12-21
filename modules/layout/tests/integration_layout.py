"""Integration tests for modules/layout: DI container, CLI/MCP wiring, in-process exec, and error propagation."""

from __future__ import annotations

import asyncio
import contextlib
import io
import sys
import types
from collections.abc import Iterator

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.gateway.src.taxonomy_gateway_vo import CodeExecutionOutcomeVO, CodeExecutionVO
from modules.layout.src import ILayoutAggregate, create_layout_container, create_layout_feature
from modules.layout.src.taxonomy_layout_error import LayoutExecutionError
from modules.layout.src.taxonomy_layout_vo import (
    ObjectDeletionRequestVO,
    SceneInspectionRequestVO,
)
from modules.mcp.src.root_mcp_container import create_mcp_feature
from modules.mcp.src.taxonomy_mcp_vo import ToolName


class _DummyExecutor(ICodeExecutionProtocol):
    def execute_blender_code(self, request: CodeExecutionVO) -> CodeExecutionOutcomeVO:
        _ = request
        return CodeExecutionOutcomeVO(
            status="success",
            output='{"scene_name": "Main", "changed": true, "target_name": "Cube"}',
        )


class _InProcessBpyExecutor(ICodeExecutionProtocol):
    """Execute generated Blender Python code in-process against a fake bpy module."""

    def __init__(self, fake_bpy: types.ModuleType) -> None:
        self._fake_bpy = fake_bpy
        self.executed_codes: list[str] = []

    def execute_blender_code(self, request: CodeExecutionVO) -> CodeExecutionOutcomeVO:
        code = str(getattr(request, "code", request))
        self.executed_codes.append(code)
        stdout = io.StringIO()
        ns: dict[str, object] = {"__builtins__": __builtins__}
        previous = sys.modules.get("bpy")
        sys.modules["bpy"] = self._fake_bpy
        try:
            with contextlib.redirect_stdout(stdout):
                exec(code, ns)  # nosec B102
        finally:
            if previous is None:
                sys.modules.pop("bpy", None)
            else:
                sys.modules["bpy"] = previous
        return CodeExecutionOutcomeVO(status="success", output=stdout.getvalue().strip())


class _FailingExecutor(ICodeExecutionProtocol):
    def __init__(self, mode: str) -> None:
        self._mode = mode

    def execute_blender_code(self, request: CodeExecutionVO) -> CodeExecutionOutcomeVO:
        _ = request
        if self._mode == "raise":
            raise RuntimeError("Socket timeout")
        return CodeExecutionOutcomeVO(
            status="success",
            output='{"error_message": "Object not found: Missing"}',
        )


class _FakeObjectCollection:
    def __init__(self, items: dict[str, object]) -> None:
        self._items = items

    def get(self, name: str) -> object | None:
        return self._items.get(name)

    def remove(self, obj: object, _do_unlink: bool = True, **_: object) -> None:
        name = getattr(obj, "name", "")
        self._items.pop(name, None)

    def __iter__(self) -> Iterator[object]:
        return iter(self._items.values())

    def __len__(self) -> int:
        return len(self._items)


class _FakeBpyModule(types.ModuleType):
    data: object
    context: object
    app: object


def _make_fake_bpy() -> types.ModuleType:
    cube = types.SimpleNamespace(
        name="Cube",
        type="MESH",
        hide_viewport=False,
        parent=None,
        users_collection=(),
        location=(0.0, 0.0, 0.0),
        rotation_euler=(0.0, 0.0, 0.0),
        scale=(1.0, 1.0, 1.0),
        matrix_world=[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
        data=types.SimpleNamespace(name="CubeMesh", users=1),
    )
    objects = _FakeObjectCollection({"Cube": cube})
    scene_col = types.SimpleNamespace(name="Scene Collection", objects=[], children=[])
    scene = types.SimpleNamespace(
        name="Main",
        objects=objects,
        collection=scene_col,
        render=types.SimpleNamespace(engine="CYCLES"),
        unit_settings=types.SimpleNamespace(system="METRIC", scale_length=1.0),
        camera=None,
        frame_current=1,
        frame_start=1,
        frame_end=250,
    )
    mod = _FakeBpyModule("bpy")
    mod.data = types.SimpleNamespace(
        objects=objects,
        collections=_FakeObjectCollection({}),
        meshes=[],
        orphans_purge=lambda: None,
    )
    mod.context = types.SimpleNamespace(
        scene=scene,
        view_layer=types.SimpleNamespace(objects=types.SimpleNamespace(active=None)),
    )
    mod.app = types.SimpleNamespace(version=(4, 2, 0))
    return mod


def test_layout_di_wiring_integration() -> None:
    container = create_layout_container(code_executor=_DummyExecutor())
    agg = container.aggregate
    assert isinstance(agg, ILayoutAggregate)

    router = CliActionRouter(object(), layout=agg)
    res = router.execute_action("get_scene_info", {"limit": 5})
    assert res["scene_name"] == "Main"

    mcp = create_mcp_feature()
    assert isinstance(mcp.layout, ILayoutAggregate)


def test_mcp_routes_layout_actions_through_dispatcher() -> None:
    mcp = create_mcp_feature()
    # Missing required collection_name should return an error envelope via dispatcher schema validation.
    envelope = asyncio.run(
        mcp.routing.route_tool_call(ToolName("execute_command"), {"action": "create_collection", "args": {}})
    )
    assert getattr(envelope, "success", None) is False
    assert getattr(envelope, "error_category", None) == "validation_error"


def test_layout_code_executor_runs_generated_code_in_process() -> None:
    fake_bpy = _make_fake_bpy()
    executor = _InProcessBpyExecutor(fake_bpy)
    agg = create_layout_feature(code_executor=executor)

    info = asyncio.run(agg.get_scene_info(SceneInspectionRequestVO(limit=10)))
    assert info.scene_name == "Main"
    assert info.total_object_count == 1
    assert info.objects[0]["name"] == "Cube"
    assert len(executor.executed_codes) == 1

    deleted = asyncio.run(agg.delete_object(ObjectDeletionRequestVO(object_name="Cube")))
    assert deleted.changed is True
    assert deleted.target_name == "Cube"


def test_layout_error_propagation() -> None:
    agg_raise = create_layout_feature(code_executor=_FailingExecutor("raise"))
    with pytest.raises(RuntimeError, match="Socket timeout"):
        asyncio.run(agg_raise.get_scene_info(SceneInspectionRequestVO(limit=5)))

    agg_inproc = create_layout_feature(code_executor=_InProcessBpyExecutor(_make_fake_bpy()))
    with pytest.raises(LayoutExecutionError, match="Object not found: Missing"):
        asyncio.run(agg_inproc.delete_object(ObjectDeletionRequestVO(object_name="Missing")))
