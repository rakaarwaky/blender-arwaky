from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import pytest

from modules.geometry.src.capabilities_geometry_nodes_graph_executor import GeometryGraphExecutor
from modules.geometry.src.root_geometry_nodes_container import create_geometry_nodes_feature
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryCurveConversionRequestVO,
    GeometryCurveRequestVO,
    GeometryFieldRequestVO,
    GeometryGraphRequestVO,
    GeometryGreasePencilRequestVO,
    GeometryImportRequestVO,
    GeometryInstanceRequestVO,
    GeometryMeshConversionRequestVO,
    GeometryMeshRequestVO,
    GeometryNodeGroupVO,
    GeometryNodeMutationVO,
    GeometryPointsRequestVO,
    GeometryRoutingRequestVO,
    GeometrySceneRequestVO,
    GeometryTransformRequestVO,
    GeometryUVRequestVO,
    GeometryVolumeRequestVO,
)


class FakeGateway:
    """Record every generated-code call and replay a per-call success payload or failure.

    ``outcomes`` is either a Mapping (replayed for every call) or a list/callable that
    yields the next result in call order — a Mapping success payload, an Exception
    instance, or a callable ``(code) -> Mapping`` for per-call routing decisions.
    """

    def __init__(self, outcomes: Any) -> None:
        self.outcomes = outcomes
        self.codes: list[str] = []
        self.calls = 0

    async def execute_blender_code(self, code: str) -> Mapping[str, Any]:
        self.codes.append(code)
        self.calls += 1
        outcome: Any = self.outcomes
        if isinstance(self.outcomes, (list, tuple)) and self.calls <= len(self.outcomes):
            outcome = self.outcomes[self.calls - 1]
        elif callable(self.outcomes) and not isinstance(self.outcomes, Mapping):
            outcome = self.outcomes(code)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _mutation_payload(group_name: str = "Geometry", **extra: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "group_name": group_name,
        "changed": True,
        "object_name": None,
        "modifier_name": None,
        "message": "ok",
        "warnings": [],
    }
    payload.update(extra)
    return payload


def _group_payload(group_name: str = "Geometry") -> dict[str, object]:
    return {
        "name": group_name,
        "node_count": 2,
        "links": [
            {
                "from_node": "Group Input",
                "from_socket": "Geometry",
                "to_node": "Group Output",
                "to_socket": "Geometry",
            }
        ],
        "sockets": [{"name": "Geometry", "socket_type": "NodeSocketGeometry", "is_output": True}],
    }


@pytest.mark.asyncio
async def test_geometry_nodes_inspection_returns_typed_group() -> None:
    gateway = FakeGateway(_group_payload("Geometry"))

    result = await create_geometry_nodes_feature(gateway).inspect_group("Geometry")

    assert result.name == "Geometry"
    assert result.node_count == 2
    assert result.links[0].from_node == "Group Input"
    assert '"Geometry"' in gateway.codes[0]


@pytest.mark.asyncio
async def test_geometry_nodes_group_mutation_delegates_through_gateway() -> None:
    gateway = FakeGateway(_mutation_payload("Geometry", object_name="Cube", modifier_name="GeometryNodes"))

    result = await create_geometry_nodes_feature(gateway).create_group("Geometry", "Cube")

    assert result.group_name == "Geometry"
    assert result.changed is True
    assert len(gateway.codes) == 1


@pytest.mark.asyncio
async def test_geometry_nodes_gateway_result_must_be_an_object() -> None:
    gateway = FakeGateway(["invalid"])

    with pytest.raises(RuntimeError, match="non-object"):
        await GeometryGraphExecutor(gateway).inspect_group("Geometry")


@pytest.mark.asyncio
async def test_geometry_nodes_gateway_can_raise_injected_failures() -> None:
    gateway = FakeGateway([RuntimeError("gateway down"), ValueError("bad call")])

    with pytest.raises(RuntimeError, match="gateway down"):
        await create_geometry_nodes_feature(gateway).inspect_group("Geometry")
    with pytest.raises(ValueError, match="bad call"):
        await create_geometry_nodes_feature(gateway).create_group("Geometry")


@pytest.mark.asyncio
async def test_fr001_graph_validation_and_dispatch() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree"), _mutation_payload("GeoTree")])
    feature = create_geometry_nodes_feature(gateway)

    with pytest.raises(ValueError, match="limit"):
        await feature.inspect_group("GeoTree", limit=1001)

    with pytest.raises(ValueError, match="Unsupported bake operation"):
        await feature.execute(
            GeometryGraphRequestVO(
                group_name="GeoTree",
                action="bake_modifier",
                object_name="Cube",
                bake_operation="invalid_op",
            )
        )

    res = await feature.execute(
        GeometryGraphRequestVO(
            group_name="GeoTree",
            action="instantiate_node_group",
            node_type="GeometryNodeGroup",
            target_group_name="SubGroup",
        )
    )
    assert isinstance(res, GeometryNodeMutationVO)
    assert res.changed is True


@pytest.mark.asyncio
async def test_graph_actions_reject_unknown_actions() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
    feature = create_geometry_nodes_feature(gateway)

    with pytest.raises(ValueError, match="Unsupported graph action"):
        await feature.execute(
            GeometryGraphRequestVO(group_name="GeoTree", action="bogus_graph_action")  # type: ignore[arg-type]
        )


@pytest.mark.asyncio
async def test_fr002_mesh_primitive_and_topology_validation_routes_mesh_code() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(4)])
    feature = create_geometry_nodes_feature(gateway)

    cube = await feature.execute(
        GeometryMeshRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeMeshCube",
            dimensions=(2.0, 2.0, 2.0),
        )
    )
    assert isinstance(cube, GeometryNodeMutationVO)
    assert cube.changed is True
    assert '"Mesh"' in gateway.codes[0]

    with pytest.raises(ValueError, match="radius"):
        await feature.execute(
            GeometryMeshRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeMeshUVSphere",
                radius=0.0,
            )
        )

    with pytest.raises(ValueError, match="cuts"):
        await feature.execute(
            GeometryMeshRequestVO(
                group_name="GeoTree",
                action="configure_mesh_topology",
                node_type="GeometryNodeSubdivideMesh",
                cuts=0,
            )
        )

    with pytest.raises(ValueError, match="Unsupported mesh action"):
        await feature.execute(
            GeometryMeshRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeMeshCube",
                action="bogus_mesh_action",  # type: ignore[arg-type]
            )
        )


@pytest.mark.asyncio
async def test_fr003_mesh_conversion_validation() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(3)])
    feature = create_geometry_nodes_feature(gateway)

    pts = await feature.execute(
        GeometryMeshConversionRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeMeshToPoints",
            selection_mode="all",
        )
    )
    assert isinstance(pts, GeometryNodeMutationVO)
    assert pts.changed is True
    assert '"MeshConversion"' in gateway.codes[0]

    with pytest.raises(ValueError, match="resolution"):
        await feature.execute(
            GeometryMeshConversionRequestVO(
                group_name="GeoTree",
                action="configure_conversion_node",
                node_type="GeometryNodeMeshToVolume",
                resolution=0,
            )
        )


@pytest.mark.asyncio
async def test_fr004_curve_validation() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(5)])
    feature = create_geometry_nodes_feature(gateway)

    circle = await feature.execute(
        GeometryCurveRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeCurvePrimitiveCircle",
            resolution=32,
        )
    )
    assert isinstance(circle, GeometryNodeMutationVO)
    assert circle.changed is True
    assert '"Curve"' in gateway.codes[0]

    with pytest.raises(ValueError, match="resolution"):
        await feature.execute(
            GeometryCurveRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeCurvePrimitiveCircle",
                resolution=2,
            )
        )

    with pytest.raises(ValueError, match="radius"):
        await feature.execute(
            GeometryCurveRequestVO(
                group_name="GeoTree",
                action="configure_curve_spline",
                node_type="GeometryNodeSetCurveRadius",
                radius="1",
            )
        )

    with pytest.raises(ValueError, match="radius"):
        await feature.execute(
            GeometryCurveRequestVO(
                group_name="GeoTree",
                action="configure_curve_spline",
                node_type="GeometryNodeSetCurveRadius",
                radius=True,  # type: ignore[arg-type]
            )
        )


@pytest.mark.asyncio
async def test_fr005_curve_conversion_validation() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(3)])
    feature = create_geometry_nodes_feature(gateway)

    res = await feature.execute(
        GeometryCurveConversionRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeCurveToMesh",
            profile_point_count=4,
        )
    )
    assert isinstance(res, GeometryNodeMutationVO)
    assert res.changed is True
    assert '"CurveConversion"' in gateway.codes[0]

    with pytest.raises(ValueError, match="profile_point_count"):
        await feature.execute(
            GeometryCurveConversionRequestVO(
                group_name="GeoTree",
                action="configure_curve_conversion",
                node_type="GeometryNodeCurveToMesh",
                profile_point_count=0,
            )
        )


@pytest.mark.asyncio
async def test_fr006_points_validation() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(4)])
    feature = create_geometry_nodes_feature(gateway)

    res = await feature.execute(
        GeometryPointsRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodePoints",
            count=100,
        )
    )
    assert isinstance(res, GeometryNodeMutationVO)
    assert res.changed is True
    assert '"Points"' in gateway.codes[0]

    with pytest.raises(ValueError, match="grid_dimensions"):
        await feature.execute(
            GeometryPointsRequestVO(
                group_name="GeoTree",
                action="distribute_points",
                node_type="GeometryNodeDistributePointsInGrid",
                grid_dimensions=(4, 0, 4),
            )
        )

    with pytest.raises(ValueError, match="3 axes"):
        await feature.execute(
            GeometryPointsRequestVO(
                group_name="GeoTree",
                action="distribute_points",
                node_type="GeometryNodeDistributePointsInGrid",
                grid_dimensions=(4, 4),  # type: ignore[arg-type]
            )
        )


@pytest.mark.asyncio
async def test_fr007_instance_validation() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(4)])
    feature = create_geometry_nodes_feature(gateway)

    res = await feature.execute(
        GeometryInstanceRequestVO(
            group_name="GeoTree",
            action="configure_instance_transform",
            node_type="GeometryNodeRotateInstances",
            rotation_axis="Z",
            rotation_angle=90.0,
        )
    )
    assert isinstance(res, GeometryNodeMutationVO)
    assert res.changed is True
    assert '"Instance"' in gateway.codes[0]

    with pytest.raises(ValueError, match="cluster_threshold"):
        await feature.execute(
            GeometryInstanceRequestVO(
                group_name="GeoTree",
                action="configure_instance_transform",
                node_type="GeometryNodeClusterByDistance",
                cluster_threshold=-1.0,
            )
        )


@pytest.mark.asyncio
async def test_fr008_field_validation_and_metadata() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(4)])
    feature = create_geometry_nodes_feature(gateway)

    res = await feature.execute(
        GeometryFieldRequestVO(
            group_name="GeoTree",
            node_type="GeometryNodeStoreNamedAttribute",
            attribute_name="custom_weight",
            domain="POINT",
        )
    )
    assert isinstance(res, GeometryNodeMutationVO)
    assert res.changed is True
    assert '"Field"' in gateway.codes[0]

    with pytest.raises(ValueError, match="attribute_name"):
        await feature.execute(
            GeometryFieldRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeStoreNamedAttribute",
                attribute_name="",
                domain="POINT",
            )
        )

    meta_gateway = FakeGateway(
        {
            "name": "GeoTree",
            "node_count": 3,
            "links": [],
            "sockets": [],
            "attribute_names": ["custom_weight"],
        }
    )
    meta = await create_geometry_nodes_feature(meta_gateway).execute(
        GeometryFieldRequestVO(
            group_name="GeoTree",
            action="query_attribute_metadata",
            node_type="GeometryNodeGetAttributeNames",
        )
    )
    assert isinstance(meta, GeometryNodeGroupVO)
    assert meta.attribute_names == ("custom_weight",)


@pytest.mark.asyncio
async def test_orchestrator_rejects_unknown_subsystem_actions() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree")] * 2)
    feature = create_geometry_nodes_feature(gateway)
    with pytest.raises(ValueError, match="Unsupported curve conversion action"):
        await feature.execute(
            GeometryCurveConversionRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeCurveToMesh",
                action="configure_curve_conversion_typo",  # type: ignore[arg-type]
            )
        )


@pytest.mark.asyncio
async def test_set_link_requires_all_socket_fields() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
    feature = create_geometry_nodes_feature(gateway)
    with pytest.raises(ValueError, match="set_link requires"):
        await feature.execute(
            GeometryGraphRequestVO(
                group_name="GeoTree",
                action="set_link",
                from_node="A",
                from_socket="Out",
            )
        )


@pytest.mark.asyncio
async def test_bind_modifier_requires_object_name() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
    feature = create_geometry_nodes_feature(gateway)
    with pytest.raises(ValueError, match="bind_modifier requires object_name"):
        await feature.execute(GeometryGraphRequestVO(group_name="GeoTree", action="bind_modifier"))


@pytest.mark.asyncio
async def test_set_link_duplicate_link_reports_changed_false() -> None:
    def _route(_code: str) -> dict[str, object]:
        return {"group_name": "GeoTree", "changed": False, "message": "Link already exists"}

    gateway = FakeGateway(_route)
    result = await create_geometry_nodes_feature(gateway).set_link("GeoTree", "A", "Out", "B", "In")
    assert result.changed is False
    assert result.message == "Link already exists"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("req", "error_message"),
    [
        (
            GeometryTransformRequestVO(group_name="GeoTree", node_type="GeometryNodeJoinGeometry"),
            "IGeometryTransformProtocol is not wired yet",
        ),
        (
            GeometryUVRequestVO(group_name="GeoTree", node_type="GeometryNodeUVUnwrap"),
            "IGeometryUVProtocol is not wired yet",
        ),
        (
            GeometryVolumeRequestVO(group_name="GeoTree", node_type="GeometryNodeVolumeCube"),
            "IGeometryVolumeProtocol is not wired yet",
        ),
        (
            GeometryImportRequestVO(group_name="GeoTree", node_type="GeometryNodeImportOBJ"),
            "IGeometryImportProtocol is not wired yet",
        ),
        (
            GeometrySceneRequestVO(group_name="GeoTree", node_type="GeometryNodeObjectInfo"),
            "IGeometrySceneProtocol is not wired yet",
        ),
        (
            GeometryGreasePencilRequestVO(group_name="GeoTree", node_type="GeometryNodeGreasePencilToCurves"),
            "IGeometryGreasePencilProtocol is not wired yet",
        ),
        (
            GeometryRoutingRequestVO(group_name="GeoTree", node_type="GeometryNodeSwitch"),
            "IGeometryRoutingProtocol is not wired yet",
        ),
    ],
)
async def test_unwired_part_b_protocols_raise_specific_runtime_error(
    req: Any,
    error_message: str,
) -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
    feature = create_geometry_nodes_feature(gateway)
    with pytest.raises(RuntimeError, match=error_message):
        await feature.execute(req)


@pytest.mark.asyncio
async def test_graph_happy_paths_set_link_bind_modifier_and_bake_modifier() -> None:
    gateway = FakeGateway([_mutation_payload("GeoTree") for _ in range(3)])
    feature = create_geometry_nodes_feature(gateway)

    link_res = await feature.set_link("GeoTree", "A", "Out", "B", "In")
    assert link_res.changed is True
    assert "group.links.new" in gateway.codes[0]

    bind_res = await feature.bind_modifier("Cube", "GeoTree", enabled=True)
    assert bind_res.changed is True
    assert "modifier.show_viewport = bool(enabled_val)" in gateway.codes[1]

    bake_res = await feature.execute(
        GeometryGraphRequestVO(
            group_name="GeoTree",
            action="bake_modifier",
            object_name="Cube",
            bake_operation="bake_single",
            bake_index=0,
        )
    )
    assert isinstance(bake_res, GeometryNodeMutationVO)
    assert bake_res.changed is True
    assert "geometry_node_bake_" in gateway.codes[2]


@pytest.mark.asyncio
async def test_unknown_request_type_raises_value_error() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
    feature = create_geometry_nodes_feature(gateway)
    with pytest.raises(ValueError, match="Unsupported geometry request type"):
        await feature.execute("not-a-request")  # type: ignore[arg-type]
