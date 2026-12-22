"""Geometry Nodes agent orchestrator implementing IGeometryNodesAggregate."""

from __future__ import annotations

from modules.geometry.src.contract_geometry_nodes_aggregate import IGeometryNodesAggregate
from modules.geometry.src.contract_geometry_nodes_protocol import (
    IGeometryCurveConversionProtocol,
    IGeometryCurveProtocol,
    IGeometryFieldProtocol,
    IGeometryGraphProtocol,
    IGeometryGreasePencilProtocol,
    IGeometryImportProtocol,
    IGeometryInstanceProtocol,
    IGeometryMeshConversionProtocol,
    IGeometryMeshProtocol,
    IGeometryPointsProtocol,
    IGeometryRoutingProtocol,
    IGeometrySceneProtocol,
    IGeometryTransformProtocol,
    IGeometryUVProtocol,
    IGeometryVolumeProtocol,
)
from modules.geometry.src.taxonomy_geometry_nodes_constant import DEFAULT_INSPECT_LIMIT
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
    GeometryOperationRequest,
    GeometryOperationResult,
    GeometryPointsRequestVO,
    GeometryRoutingRequestVO,
    GeometrySceneRequestVO,
    GeometryTransformRequestVO,
    GeometryUVRequestVO,
    GeometryVolumeRequestVO,
)


# ─── Block 1: Module Declaration ───
class GeometryNodesOrchestrator(IGeometryNodesAggregate):
    """Coordinate Geometry Nodes subsystem protocols without owning transport concerns."""

    def __init__(
        self,
        graph: IGeometryGraphProtocol,
        mesh: IGeometryMeshProtocol,
        mesh_conversion: IGeometryMeshConversionProtocol,
        curve: IGeometryCurveProtocol,
        curve_conversion: IGeometryCurveConversionProtocol,
        points: IGeometryPointsProtocol,
        instance: IGeometryInstanceProtocol,
        field: IGeometryFieldProtocol,
        transform: IGeometryTransformProtocol | None = None,
        uv: IGeometryUVProtocol | None = None,
        volume: IGeometryVolumeProtocol | None = None,
        importer: IGeometryImportProtocol | None = None,
        scene: IGeometrySceneProtocol | None = None,
        grease_pencil: IGeometryGreasePencilProtocol | None = None,
        routing: IGeometryRoutingProtocol | None = None,
    ) -> None:
        self._graph = graph
        self._mesh = mesh
        self._mesh_conversion = mesh_conversion
        self._curve = curve
        self._curve_conversion = curve_conversion
        self._points = points
        self._instance = instance
        self._field = field
        self._transform = transform
        self._uv = uv
        self._volume = volume
        self._importer = importer
        self._scene = scene
        self._grease_pencil = grease_pencil
        self._routing = routing

    # ─── Block 2: Module Contract ───
    async def inspect_group(self, group_name: str, limit: int = DEFAULT_INSPECT_LIMIT) -> GeometryNodeGroupVO:
        return await self._graph.inspect_group(group_name, limit)

    async def create_group(self, group_name: str, object_name: str | None = None) -> GeometryNodeMutationVO:
        return await self._graph.create_group(group_name, object_name)

    async def set_link(
        self,
        group_name: str,
        from_node: str,
        from_socket: str,
        to_node: str,
        to_socket: str,
    ) -> GeometryNodeMutationVO:
        return await self._graph.set_link(group_name, from_node, from_socket, to_node, to_socket)

    async def bind_modifier(
        self,
        object_name: str,
        group_name: str,
        enabled: bool | None = None,
    ) -> GeometryNodeMutationVO:
        return await self._graph.bind_modifier(object_name, group_name, enabled)

    async def execute(self, request: GeometryOperationRequest) -> GeometryOperationResult:
        if isinstance(request, GeometryGraphRequestVO):
            return await self._dispatch_graph(request)
        if isinstance(
            request,
            (
                GeometryMeshRequestVO,
                GeometryMeshConversionRequestVO,
                GeometryCurveRequestVO,
                GeometryCurveConversionRequestVO,
                GeometryPointsRequestVO,
                GeometryInstanceRequestVO,
                GeometryFieldRequestVO,
            ),
        ):
            return await self._dispatch_part_a(request)
        return await self._dispatch_part_b(request)

    # ─── Block 3: Module Helpers ───
    async def _dispatch_part_a(self, request: GeometryOperationRequest) -> GeometryOperationResult:
        if isinstance(request, GeometryMeshRequestVO):
            if request.action == "create_mesh_primitive":
                return await self._mesh.create_mesh_primitive(request)
            if request.action == "configure_mesh_topology":
                return await self._mesh.configure_mesh_topology(request)
            raise ValueError(f"Unsupported mesh action: {request.action}")
        if isinstance(request, GeometryMeshConversionRequestVO):
            if request.action == "create_conversion_node":
                return await self._mesh_conversion.create_conversion_node(request)
            if request.action == "configure_conversion_node":
                return await self._mesh_conversion.configure_conversion_node(request)
            raise ValueError(f"Unsupported mesh conversion action: {request.action}")
        if isinstance(request, GeometryCurveRequestVO):
            if request.action == "create_curve_primitive":
                return await self._curve.create_curve_primitive(request)
            if request.action == "configure_curve_spline":
                return await self._curve.configure_curve_spline(request)
            raise ValueError(f"Unsupported curve action: {request.action}")
        if isinstance(request, GeometryCurveConversionRequestVO):
            if request.action == "create_curve_conversion":
                return await self._curve_conversion.create_curve_conversion(request)
            if request.action == "configure_curve_conversion":
                return await self._curve_conversion.configure_curve_conversion(request)
            raise ValueError(f"Unsupported curve conversion action: {request.action}")
        return await self._dispatch_part_a_tail(request)

    async def _dispatch_part_a_tail(self, request: GeometryOperationRequest) -> GeometryOperationResult:
        if isinstance(request, GeometryPointsRequestVO):
            if request.action == "create_points_node":
                return await self._points.create_points_node(request)
            if request.action == "configure_points_node":
                return await self._points.configure_points_node(request)
            if request.action == "distribute_points":
                return await self._points.distribute_points(request)
            raise ValueError(f"Unsupported points action: {request.action}")
        if isinstance(request, GeometryInstanceRequestVO):
            if request.action == "create_instance_transform":
                return await self._instance.create_instance_transform(request)
            if request.action == "configure_instance_transform":
                return await self._instance.configure_instance_transform(request)
            raise ValueError(f"Unsupported instance action: {request.action}")
        if isinstance(request, GeometryFieldRequestVO):
            if request.action == "create_field_node":
                return await self._field.create_field_node(request)
            if request.action == "configure_field_node":
                return await self._field.configure_field_node(request)
            if request.action == "query_attribute_metadata":
                return await self._field.query_attribute_metadata(request)
            raise ValueError(f"Unsupported field action: {request.action}")
        raise ValueError(f"Unsupported geometry request type: {type(request).__name__}")

    async def _dispatch_graph(self, request: GeometryGraphRequestVO) -> GeometryOperationResult:
        if request.action == "inspect_group":
            return await self._graph.inspect_group(request.group_name, request.limit)
        if request.action == "create_group":
            return await self._graph.create_group(request.group_name, request.object_name)
        if request.action == "set_link":
            if not (request.from_node and request.from_socket and request.to_node and request.to_socket):
                raise ValueError("set_link requires from_node, from_socket, to_node, and to_socket")
            return await self._graph.set_link(
                request.group_name,
                request.from_node,
                request.from_socket,
                request.to_node,
                request.to_socket,
            )
        if request.action == "bind_modifier":
            if not request.object_name:
                raise ValueError("bind_modifier requires object_name")
            return await self._graph.bind_modifier(request.object_name, request.group_name, request.enabled)
        if request.action == "bake_modifier":
            return await self._graph.bake_modifier(request)
        if request.action == "instantiate_node_group":
            return await self._graph.instantiate_node_group(request)
        raise ValueError(f"Unsupported graph action: {request.action}")

    async def _dispatch_part_b(self, request: GeometryOperationRequest) -> GeometryOperationResult:
        if isinstance(request, GeometryTransformRequestVO):
            if self._transform is None:
                raise RuntimeError("IGeometryTransformProtocol is not wired yet")
            if request.action == "apply_transform":
                return await self._transform.apply_transform(request)
            if request.action == "join_geometry":
                return await self._transform.join_geometry(request)
            if request.action == "separate_geometry":
                return await self._transform.separate_geometry(request)
            if request.action == "set_position":
                return await self._transform.set_position(request)
            raise ValueError(f"Unsupported transform action: {request.action}")
        if isinstance(request, GeometryUVRequestVO):
            if self._uv is None:
                raise RuntimeError("IGeometryUVProtocol is not wired yet")
            if request.action == "create_uv_node":
                return await self._uv.create_uv_node(request)
            if request.action == "configure_uv_node":
                return await self._uv.configure_uv_node(request)
            if request.action == "assign_material":
                return await self._uv.assign_material(request)
            raise ValueError(f"Unsupported UV action: {request.action}")
        if isinstance(request, GeometryVolumeRequestVO):
            if self._volume is None:
                raise RuntimeError("IGeometryVolumeProtocol is not wired yet")
            if request.action == "create_volume_node":
                return await self._volume.create_volume_node(request)
            if request.action == "configure_volume_node":
                return await self._volume.configure_volume_node(request)
            if request.action == "solve_grid":
                return await self._volume.solve_grid(request)
            raise ValueError(f"Unsupported volume action: {request.action}")
        return await self._dispatch_part_b_tail(request)

    async def _dispatch_part_b_tail(self, request: GeometryOperationRequest) -> GeometryOperationResult:
        if isinstance(request, GeometryImportRequestVO):
            if self._importer is None:
                raise RuntimeError("IGeometryImportProtocol is not wired yet")
            if request.action == "create_import_node":
                return await self._importer.create_import_node(request)
            if request.action == "configure_import_node":
                return await self._importer.configure_import_node(request)
            raise ValueError(f"Unsupported import action: {request.action}")
        if isinstance(request, GeometrySceneRequestVO):
            if self._scene is None:
                raise RuntimeError("IGeometrySceneProtocol is not wired yet")
            if request.action == "create_scene_reference":
                return await self._scene.create_scene_reference(request)
            if request.action == "configure_scene_reference":
                return await self._scene.configure_scene_reference(request)
            raise ValueError(f"Unsupported scene action: {request.action}")
        if isinstance(request, GeometryGreasePencilRequestVO):
            if self._grease_pencil is None:
                raise RuntimeError("IGeometryGreasePencilProtocol is not wired yet")
            if request.action == "create_grease_pencil_node":
                return await self._grease_pencil.create_grease_pencil_node(request)
            if request.action == "configure_grease_pencil_node":
                return await self._grease_pencil.configure_grease_pencil_node(request)
            raise ValueError(f"Unsupported grease pencil action: {request.action}")
        if isinstance(request, GeometryRoutingRequestVO):
            if self._routing is None:
                raise RuntimeError("IGeometryRoutingProtocol is not wired yet")
            if request.action == "create_routing_node":
                return await self._routing.create_routing_node(request)
            if request.action == "configure_routing_node":
                return await self._routing.configure_routing_node(request)
            raise ValueError(f"Unsupported routing action: {request.action}")
        raise ValueError(f"Unsupported geometry request type: {type(request).__name__}")
