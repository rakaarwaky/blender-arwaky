from __future__ import annotations

import sys
import types
from typing import Any

import pytest

from modules.geometry.src import taxonomy_geometry_nodes_constant as const
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryCurveConversionRequestVO,
    GeometryCurveRequestVO,
    GeometryFieldRequestVO,
    GeometryGraphRequestVO,
    GeometryInstanceRequestVO,
    GeometryMeshConversionRequestVO,
    GeometryMeshRequestVO,
    GeometryPointsRequestVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import (
    build_bake_modifier_code,
    build_bind_modifier_code,
    build_create_group_code,
    build_curve_conversion_code,
    build_curve_node_code,
    build_field_metadata_code,
    build_field_node_code,
    build_inspect_group_code,
    build_instance_node_code,
    build_instantiate_node_group_code,
    build_mesh_conversion_code,
    build_mesh_node_code,
    build_points_node_code,
    build_set_link_code,
    validate_attribute_name,
    validate_finite_vector,
    validate_int_min,
)


def _install_fake_bpy(
    monkeypatch: pytest.MonkeyPatch,
    *,
    existing_node: bool = False,
    existing_link: bool = False,
    modifier_show_viewport: bool = False,
) -> dict[str, Any]:
    class FakeSocket:
        def __init__(self, name: str) -> None:
            self.name = name
            self.default_value: Any = None

    class FakeLink:
        def __init__(self, from_node: Any, from_socket: Any, to_node: Any, to_socket: Any) -> None:
            self.from_node = from_node
            self.from_socket = from_socket
            self.to_node = to_node
            self.to_socket = to_socket

    class FakeNode:
        def __init__(self, node_type: str, name: str) -> None:
            self.bl_idname = node_type
            self.name = name
            self.node_tree: Any = None
            self.outputs = {"Out": FakeSocket("Out")}
            self.inputs = {"In": FakeSocket("In"), "dimensions": FakeSocket("dimensions")}

    class FakeNodes(dict):
        def new(self, node_type: str) -> FakeNode:
            node = FakeNode(node_type, node_type)
            self[node_type] = node
            return node

    class FakeLinks(list):
        def new(self, from_socket: Any, to_socket: Any) -> FakeLink:
            link = FakeLink(FakeNode("A", "A"), from_socket, FakeNode("B", "B"), to_socket)
            self.append(link)
            return link

    class FakeGroup:
        def __init__(self, name: str) -> None:
            self.name = name
            self.nodes = FakeNodes()
            self.links = FakeLinks()
            self.interface = None

    class FakeBake:
        def __init__(self, bake_id: int) -> None:
            self.bake_id = bake_id

    class FakeModifier:
        def __init__(self, name: str, mod_type: str) -> None:
            self.name = name
            self.type = mod_type
            self.node_group: Any = None
            self.show_viewport = modifier_show_viewport
            self.bakes = [FakeBake(7)]

    class FakeModifiers(list):
        def get(self, name: str) -> Any:
            return next((m for m in self if m.name == name), None)

        def new(self, name: str, type: str) -> FakeModifier:
            mod = FakeModifier(name, type)
            self.append(mod)
            return mod

    class FakeObject:
        def __init__(self, name: str) -> None:
            self.name = name
            self.modifiers = FakeModifiers([FakeModifier("GeometryNodes", "NODES")])

    group = FakeGroup("GeoTree")
    src = FakeNode("Src", "Src")
    dst = FakeNode("Dst", "Dst")
    group.nodes["Src"] = src
    group.nodes["Dst"] = dst
    if existing_node:
        group.nodes["GeometryNodeMeshCube"] = FakeNode("GeometryNodeMeshCube", "GeometryNodeMeshCube")
    if existing_link:
        group.links.append(FakeLink(src, src.outputs["Out"], dst, dst.inputs["In"]))

    node_groups = {"GeoTree": group, "SubGroup": FakeGroup("SubGroup")}
    objects = {"Cube": FakeObject("Cube")}

    bpy_mod = types.ModuleType("bpy")
    bpy_mod.data = types.SimpleNamespace(node_groups=node_groups, objects=objects)  # type: ignore[attr-defined]
    bake_calls: list[dict[str, Any]] = []

    def _bake_op(**kwargs: Any) -> None:
        bake_calls.append(kwargs)

    bpy_mod.ops = types.SimpleNamespace(  # type: ignore[attr-defined]
        object=types.SimpleNamespace(geometry_node_bake_bake_single=_bake_op)
    )
    monkeypatch.setitem(sys.modules, "bpy", bpy_mod)
    return {"group": group, "objects": objects, "bake_calls": bake_calls, "node_groups": node_groups}


def _exec_generated(code: str) -> dict[str, Any]:
    ns: dict[str, Any] = {}
    exec(compile(code, "<generated>", "exec"), ns)
    return ns["result"]


def test_all_12_builders_emit_compilable_python() -> None:
    samples = [
        build_inspect_group_code("GeoTree", 256),
        build_create_group_code("GeoTree", "Cube"),
        build_set_link_code("GeoTree", "Src", "Out", "Dst", "In"),
        build_bind_modifier_code("Cube", "GeoTree", True),
        build_bake_modifier_code(
            GeometryGraphRequestVO(
                group_name="GeoTree",
                action="bake_modifier",
                object_name="Cube",
                bake_operation="bake_single",
            )
        ),
        build_mesh_node_code(GeometryMeshRequestVO(group_name="GeoTree", node_type="GeometryNodeMeshCube")),
        build_mesh_conversion_code(
            GeometryMeshConversionRequestVO(group_name="GeoTree", node_type="GeometryNodeMeshToPoints")
        ),
        build_curve_node_code(
            GeometryCurveRequestVO(group_name="GeoTree", node_type="GeometryNodeCurvePrimitiveCircle")
        ),
        build_curve_conversion_code(
            GeometryCurveConversionRequestVO(group_name="GeoTree", node_type="GeometryNodeCurveToMesh")
        ),
        build_points_node_code(GeometryPointsRequestVO(group_name="GeoTree", node_type="GeometryNodePoints")),
        build_instance_node_code(
            GeometryInstanceRequestVO(group_name="GeoTree", node_type="GeometryNodeRotateInstances")
        ),
        build_field_node_code(
            GeometryFieldRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeStoreNamedAttribute",
                attribute_name="attr_1",
            )
        ),
        build_field_metadata_code(
            GeometryFieldRequestVO(group_name="GeoTree", node_type="GeometryNodeGetAttributeNames")
        ),
    ]
    for snippet in samples:
        compile(snippet, "<generated>", "exec")


@pytest.mark.parametrize("bake_op", sorted(const.VALID_BAKE_OPERATIONS))
def test_bake_builder_compiles_for_all_valid_operations(bake_op: str) -> None:
    code = build_bake_modifier_code(
        GeometryGraphRequestVO(
            group_name="GeoTree",
            action="bake_modifier",
            object_name="Cube",
            bake_operation=bake_op,
        )
    )
    compile(code, "<bake>", "exec")
    assert 'f"geometry_node_bake_' not in code


def test_generic_builder_executes_without_null_nameerror_and_respects_idempotency(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_fake_bpy(monkeypatch, existing_node=False)
    create_code = build_mesh_node_code(GeometryMeshRequestVO(group_name="GeoTree", node_type="GeometryNodeMeshCube"))
    assert "null" not in create_code
    res_create = _exec_generated(create_code)
    assert res_create["changed"] is True

    _install_fake_bpy(monkeypatch, existing_node=True)
    noop_code = build_mesh_node_code(GeometryMeshRequestVO(group_name="GeoTree", node_type="GeometryNodeMeshCube"))
    res_noop = _exec_generated(noop_code)
    assert res_noop["changed"] is False

    update_code = build_mesh_node_code(
        GeometryMeshRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeMeshCube",
            dimensions=(1.0, 2.0, 3.0),
        )
    )
    res_update = _exec_generated(update_code)
    assert res_update["changed"] is True


def test_set_link_bind_modifier_and_bake_exec_semantics(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fake_bpy(monkeypatch, existing_link=True, modifier_show_viewport=False)
    link_code = build_set_link_code("GeoTree", "Src", "Out", "Dst", "In")
    assert _exec_generated(link_code)["changed"] is False

    bind_code = build_bind_modifier_code("Cube", "GeoTree", True)
    bind_res = _exec_generated(bind_code)
    assert bind_res["changed"] is True

    state = _install_fake_bpy(monkeypatch)
    bake_code = build_bake_modifier_code(
        GeometryGraphRequestVO(
            group_name="GeoTree",
            action="bake_modifier",
            object_name="Cube",
            bake_operation="bake_single",
            bake_index=0,
        )
    )
    bake_res = _exec_generated(bake_code)
    assert bake_res["changed"] is True
    assert state["bake_calls"] == [{"session_uid": 7}]


def test_token_collision_and_json_unsafe_characters_compile() -> None:
    tricky_group = '__FROM_NODE__"quote\nline'
    tricky_node = '__TO_NODE__"quote'
    code = build_set_link_code(tricky_group, tricky_node, "Out", "Dst", "In")
    compile(code, "<tricky>", "exec")
    assert 'bpy.data.node_groups.get("__FROM_NODE__\\"quote\\nline")' in code
    assert 'group.nodes.get("__TO_NODE__\\"quote")' in code
    assert 'group.nodes.get("Dst")' in code


def test_token_collision_create_group_and_bind_modifier() -> None:
    code = build_create_group_code("a__OBJECT_NAME__", "Cube")
    compile(code, "<create_group_collision>", "exec")
    assert 'name = "a__OBJECT_NAME__"' in code

    code2 = build_bind_modifier_code("o__GROUP_NAME__", "g", None)
    compile(code2, "<bind_collision>", "exec")
    assert 'obj = bpy.data.objects.get("o__GROUP_NAME__")' in code2

    code3 = build_inspect_group_code("a__LIMIT__", 10)
    compile(code3, "<inspect_collision>", "exec")
    assert 'name = "a__LIMIT__"' in code3


def test_generic_builder_token_collision_compiles() -> None:
    code = build_mesh_node_code(GeometryMeshRequestVO(group_name="__PARAMS__", node_type="GeometryNodeMeshCube"))
    compile(code, "<generic_collision>", "exec")
    assert 'bpy.data.node_groups.get("__PARAMS__")' in code


def test_instantiate_node_group_idempotency(monkeypatch: pytest.MonkeyPatch) -> None:
    """Idempotency: first call creates node (changed=True); re-call with target already set is no-op."""
    # First call: no existing GeometryNodeGroup → created=True → changed=True
    _install_fake_bpy(monkeypatch, existing_node=False)
    code1 = build_instantiate_node_group_code(
        GeometryGraphRequestVO(
            group_name="GeoTree",
            action="instantiate_node_group",
            node_type="GeometryNodeGroup",
            target_group_name="SubGroup",
        )
    )
    res1 = _exec_generated(code1)
    assert res1["changed"] is True

    # Second call: GeometryNodeGroup already exists with node_tree == SubGroup → no-op
    state = _install_fake_bpy(monkeypatch, existing_node=False)
    sub_group = state["node_groups"]["SubGroup"]
    geo_node = types.SimpleNamespace(bl_idname="GeometryNodeGroup", name="GeometryNodeGroup", node_tree=sub_group)
    state["group"].nodes["GeometryNodeGroup"] = geo_node

    code2 = build_instantiate_node_group_code(
        GeometryGraphRequestVO(
            group_name="GeoTree",
            action="instantiate_node_group",
            node_type="GeometryNodeGroup",
            target_group_name="SubGroup",
        )
    )
    res2 = _exec_generated(code2)
    assert res2["changed"] is False


def test_generic_builder_emits_warning_for_unmatched_param(monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-None param key that matches neither a node attribute nor an input socket produces a warning."""
    _install_fake_bpy(monkeypatch, existing_node=True)
    # FakeNode has inputs {"In", "dimensions"}; radius is not in inputs nor an attribute → skipped → warning
    code = build_mesh_node_code(
        GeometryMeshRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeMeshCube",
            radius=1.0,
        )
    )
    res = _exec_generated(code)
    assert any("radius" in w for w in res["warnings"]), f"Expected radius warning, got {res['warnings']}"


@pytest.mark.parametrize("node_type", sorted(const.VALID_MESH_NODE_TYPES))
def test_all_valid_mesh_node_types_pass_builder(node_type: str) -> None:
    code = build_mesh_node_code(GeometryMeshRequestVO(group_name="Geo", node_type=node_type))
    compile(code, "<mesh>", "exec")


@pytest.mark.parametrize("node_type", sorted(const.VALID_MESH_CONVERSION_NODE_TYPES))
def test_all_valid_mesh_conversion_node_types_pass_builder(node_type: str) -> None:
    code = build_mesh_conversion_code(GeometryMeshConversionRequestVO(group_name="Geo", node_type=node_type))
    compile(code, "<mesh_conv>", "exec")


@pytest.mark.parametrize("node_type", sorted(const.VALID_CURVE_NODE_TYPES))
def test_all_valid_curve_node_types_pass_builder(node_type: str) -> None:
    code = build_curve_node_code(GeometryCurveRequestVO(group_name="Geo", node_type=node_type))
    compile(code, "<curve>", "exec")


@pytest.mark.parametrize("node_type", sorted(const.VALID_CURVE_CONVERSION_NODE_TYPES))
def test_all_valid_curve_conversion_node_types_pass_builder(node_type: str) -> None:
    code = build_curve_conversion_code(GeometryCurveConversionRequestVO(group_name="Geo", node_type=node_type))
    compile(code, "<curve_conv>", "exec")


@pytest.mark.parametrize("node_type", sorted(const.VALID_POINTS_NODE_TYPES))
def test_all_valid_points_node_types_pass_builder(node_type: str) -> None:
    code = build_points_node_code(GeometryPointsRequestVO(group_name="Geo", node_type=node_type))
    compile(code, "<points>", "exec")


@pytest.mark.parametrize("node_type", sorted(const.VALID_INSTANCE_NODE_TYPES))
def test_all_valid_instance_node_types_pass_builder(node_type: str) -> None:
    code = build_instance_node_code(GeometryInstanceRequestVO(group_name="Geo", node_type=node_type))
    compile(code, "<instance>", "exec")


@pytest.mark.parametrize("node_type", sorted(const.VALID_FIELD_NODE_TYPES))
def test_all_valid_field_node_types_pass_builder(node_type: str) -> None:
    attr = (
        "attr"
        if node_type
        in {"GeometryNodeStoreNamedAttribute", "GeometryNodeRemoveAttribute", "GeometryNodeRenameAttribute"}
        else None
    )
    code = build_field_node_code(GeometryFieldRequestVO(group_name="Geo", node_type=node_type, attribute_name=attr))
    compile(code, "<field>", "exec")


def test_validation_boundary_and_bool_rejection_cases() -> None:
    with pytest.raises(ValueError, match="limit"):
        build_inspect_group_code("Geo", 0)
    with pytest.raises(ValueError, match="limit"):
        build_inspect_group_code("Geo", True)  # type: ignore[arg-type]
    compile(build_inspect_group_code("Geo", 1000), "<limit_max>", "exec")

    with pytest.raises(ValueError, match="bake_index"):
        build_bake_modifier_code(
            GeometryGraphRequestVO(
                group_name="Geo",
                action="bake_modifier",
                object_name="Cube",
                bake_operation="bake_single",
                bake_index=-1,
            )
        )
    with pytest.raises(ValueError, match="bake_index"):
        build_bake_modifier_code(
            GeometryGraphRequestVO(
                group_name="Geo",
                action="bake_modifier",
                object_name="Cube",
                bake_operation="bake_single",
                bake_index=True,  # type: ignore[arg-type]
            )
        )

    with pytest.raises(ValueError, match="exactly 3 components"):
        validate_finite_vector((1.0, 2.0), "vec")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="finite number"):
        validate_finite_vector((True, 1.0, 1.0), "vec")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="integer >="):
        validate_int_min(True, 1, "count")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="invalid characters"):
        validate_attribute_name("1invalid")
    with pytest.raises(ValueError, match="grid_dimensions"):
        build_points_node_code(
            GeometryPointsRequestVO(
                group_name="Geo",
                node_type="GeometryNodeDistributePointsInGrid",
                grid_dimensions=(4, 0, 4),
            )
        )
    with pytest.raises(ValueError, match="3 axes"):
        build_points_node_code(
            GeometryPointsRequestVO(
                group_name="Geo",
                node_type="GeometryNodeDistributePointsInGrid",
                grid_dimensions=(4, 4),  # type: ignore[arg-type]
            )
        )
