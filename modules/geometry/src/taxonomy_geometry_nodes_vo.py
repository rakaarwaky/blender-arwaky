"""Geometry Nodes value objects shared by consumers and feature implementations."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from .taxonomy_geometry_nodes_constant import DEFAULT_INSPECT_LIMIT

GraphAction = Literal[
    "inspect_group",
    "create_group",
    "set_link",
    "bind_modifier",
    "bake_modifier",
    "instantiate_node_group",
]
MeshAction = Literal["create_mesh_primitive", "configure_mesh_topology"]
MeshConversionAction = Literal["create_conversion_node", "configure_conversion_node"]
CurveAction = Literal["create_curve_primitive", "configure_curve_spline"]
CurveConversionAction = Literal["create_curve_conversion", "configure_curve_conversion"]
PointsAction = Literal["create_points_node", "configure_points_node", "distribute_points"]
InstanceAction = Literal["create_instance_transform", "configure_instance_transform"]
FieldAction = Literal["create_field_node", "configure_field_node", "query_attribute_metadata"]
TransformAction = Literal["apply_transform", "join_geometry", "separate_geometry", "set_position"]
UVAction = Literal["create_uv_node", "configure_uv_node", "assign_material"]
VolumeAction = Literal["create_volume_node", "configure_volume_node", "solve_grid"]
ImportAction = Literal["create_import_node", "configure_import_node"]
SceneAction = Literal["create_scene_reference", "configure_scene_reference"]
GreasePencilAction = Literal["create_grease_pencil_node", "configure_grease_pencil_node"]
RoutingAction = Literal["create_routing_node", "configure_routing_node"]


@dataclass(frozen=True)
class GeometryNodeSocketVO:
    name: str
    socket_type: str
    is_output: bool


@dataclass(frozen=True)
class GeometryNodeLinkVO:
    from_node: str
    from_socket: str
    to_node: str
    to_socket: str


@dataclass(frozen=True)
class GeometryNodeGroupVO:
    name: str
    node_count: int
    links: tuple[GeometryNodeLinkVO, ...] = field(default_factory=tuple)
    sockets: tuple[GeometryNodeSocketVO, ...] = field(default_factory=tuple)
    attribute_names: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class GeometryNodeMutationVO:
    group_name: str
    changed: bool
    object_name: str | None = None
    modifier_name: str | None = None
    message: str = ""
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class GeometryGraphRequestVO:
    group_name: str
    action: GraphAction = "inspect_group"
    object_name: str | None = None
    from_node: str | None = None
    from_socket: str | None = None
    to_node: str | None = None
    to_socket: str | None = None
    modifier_name: str | None = None
    bake_operation: str | None = None
    bake_index: int = 0
    node_type: str = "GeometryNodeGroup"
    node_name: str | None = None
    target_group_name: str | None = None
    enabled: bool | None = None
    limit: int = DEFAULT_INSPECT_LIMIT


@dataclass(frozen=True)
class GeometryMeshRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: MeshAction = "create_mesh_primitive"
    dimensions: tuple[float, float, float] | None = None
    radius: float | None = None
    vertices: int | None = None
    segments: int | None = None
    rings: int | None = None
    cuts: int | None = None
    merge_distance: float | None = None
    boolean_mode: str | None = None
    bevel_offset: float | None = None
    extrude_offset: float | None = None


@dataclass(frozen=True)
class GeometryMeshConversionRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: MeshConversionAction = "create_conversion_node"
    resolution: int | None = None
    sampling_mode: str | None = None
    boundary_mode: str | None = None
    selection_mode: str | None = None


@dataclass(frozen=True)
class GeometryCurveRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: CurveAction = "create_curve_primitive"
    radius: float | None = None
    resolution: int | None = None
    spline_type: str | None = None
    nurbs_order: int | None = None
    nurbs_weight: float | None = None
    cyclic: bool | None = None
    attribute_name: str | None = None
    text: str | None = None


@dataclass(frozen=True)
class GeometryCurveConversionRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: CurveConversionAction = "create_curve_conversion"
    profile_point_count: int | None = None
    profile_node: str | None = None
    grease_pencil_object: str | None = None
    layer_name: str | None = None
    fill_open_curve: bool = False


@dataclass(frozen=True)
class GeometryPointsRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: PointsAction = "create_points_node"
    count: int | None = None
    density: float | None = None
    seed: int = 0
    radius: float | None = None
    grid_dimensions: tuple[int, int, int] | None = None
    source_geometry: str | None = None


@dataclass(frozen=True)
class GeometryInstanceRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: InstanceAction = "create_instance_transform"
    translation: tuple[float, float, float] | None = None
    rotation: tuple[float, float, float] | None = None
    scale: tuple[float, float, float] | None = None
    rotation_axis: str | None = None
    rotation_angle: float | None = None
    cluster_threshold: float | None = None


@dataclass(frozen=True)
class GeometryFieldRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: FieldAction = "create_field_node"
    attribute_name: str | None = None
    new_attribute_name: str | None = None
    domain: str | None = None
    interpolation_mode: str | None = None
    blur_radius: float | None = None
    source_geometry: str | None = None


@dataclass(frozen=True)
class GeometryTransformRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: TransformAction = "apply_transform"
    translation: tuple[float, float, float] | None = None
    rotation: tuple[float, float, float] | None = None
    scale: tuple[float, float, float] | None = None
    selection_mode: str | None = None
    distance_bound: float | None = None


@dataclass(frozen=True)
class GeometryUVRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: UVAction = "create_uv_node"
    material_name: str | None = None
    margin: float | None = None
    scale_factor: float | None = None


@dataclass(frozen=True)
class GeometryVolumeRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: VolumeAction = "create_volume_node"
    dimensions: tuple[float, float, float] | None = None
    resolution: tuple[int, int, int] | None = None
    iterations: int | None = None
    velocity_scale: float | None = None
    fillet_radius: float | None = None
    offset_value: float | None = None


@dataclass(frozen=True)
class GeometryImportRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: ImportAction = "create_import_node"
    file_path: str | None = None
    csv_columns: tuple[str, ...] = field(default_factory=tuple)
    font_size: float | None = None
    sound_name: str | None = None


@dataclass(frozen=True)
class GeometrySceneRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: SceneAction = "create_scene_reference"
    object_name: str | None = None
    camera_name: str | None = None
    collection_name: str | None = None
    bone_name: str | None = None


@dataclass(frozen=True)
class GeometryGreasePencilRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: GreasePencilAction = "create_grease_pencil_node"
    layer_name: str | None = None
    color: tuple[float, float, float] | None = None
    opacity: float | None = None
    depth: float | None = None
    softness: float | None = None


@dataclass(frozen=True)
class GeometryRoutingRequestVO:
    group_name: str
    node_type: str
    node_name: str | None = None
    action: RoutingAction = "create_routing_node"
    index: int | None = None
    menu_selection: str | None = None
    tag_value: str | None = None
    list_length: int | None = None


GeometryOperationRequest = (
    GeometryGraphRequestVO
    | GeometryMeshRequestVO
    | GeometryMeshConversionRequestVO
    | GeometryCurveRequestVO
    | GeometryCurveConversionRequestVO
    | GeometryPointsRequestVO
    | GeometryInstanceRequestVO
    | GeometryFieldRequestVO
    | GeometryTransformRequestVO
    | GeometryUVRequestVO
    | GeometryVolumeRequestVO
    | GeometryImportRequestVO
    | GeometrySceneRequestVO
    | GeometryGreasePencilRequestVO
    | GeometryRoutingRequestVO
)

GeometryOperationResult = GeometryNodeGroupVO | GeometryNodeMutationVO
