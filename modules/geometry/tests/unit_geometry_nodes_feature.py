from __future__ import annotations

import math

import pytest

from modules.geometry.src.capabilities_geometry_nodes_graph_executor import GeometryGraphExecutor
from modules.geometry.src.root_geometry_nodes_container import create_geometry_nodes_feature
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryCurveConversionRequestVO,
    GeometryCurveRequestVO,
    GeometryFieldRequestVO,
    GeometryGraphRequestVO,
    GeometryInstanceRequestVO,
    GeometryMeshConversionRequestVO,
    GeometryMeshRequestVO,
    GeometryNodeGroupVO,
    GeometryNodeMutationVO,
    GeometryPointsRequestVO,
    GeometryTransformRequestVO,
)


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str):
        self.codes.append(code)
        return self.result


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


@pytest.mark.asyncio
async def test_geometry_nodes_inspection_returns_typed_group() -> None:
    gateway = FakeGateway(
        {
            "name": "Geometry",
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
    )

    result = await create_geometry_nodes_feature(gateway).inspect_group("Geometry")

    assert result.name == "Geometry"
    assert result.node_count == 2
    assert result.links[0].from_node == "Group Input"
    assert '"Geometry"' in gateway.codes[0]


@pytest.mark.asyncio
async def test_geometry_nodes_group_mutation_delegates_through_gateway() -> None:
    gateway = FakeGateway(
        _mutation_payload("Geometry", object_name="Cube", modifier_name="GeometryNodes", message="ready")
    )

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
async def test_fr001_graph_validation_and_dispatch() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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
async def test_fr002_mesh_primitive_and_topology_validation() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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


@pytest.mark.asyncio
async def test_fr003_mesh_conversion_validation() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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
                radius=math.nan,
            )
        )


@pytest.mark.asyncio
async def test_fr005_curve_conversion_validation() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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

    with pytest.raises(ValueError, match="grid_dimensions"):
        await feature.execute(
            GeometryPointsRequestVO(
                group_name="GeoTree",
                action="distribute_points",
                node_type="GeometryNodeDistributePointsInGrid",
                grid_dimensions=(4, 0, 4),
            )
        )


@pytest.mark.asyncio
async def test_fr007_instance_validation() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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
    gateway = FakeGateway(_mutation_payload("GeoTree"))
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
async def test_part_b_unwired_protocol_raises_runtime_error() -> None:
    gateway = FakeGateway(_mutation_payload("GeoTree"))
    feature = create_geometry_nodes_feature(gateway)

    with pytest.raises(RuntimeError, match="IGeometryTransformProtocol"):
        await feature.execute(
            GeometryTransformRequestVO(
                group_name="GeoTree",
                node_type="GeometryNodeJoinGeometry",
            )
        )
