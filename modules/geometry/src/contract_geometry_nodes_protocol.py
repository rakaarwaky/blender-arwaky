"""Geometry Nodes domain contract: 15 subsystem protocol interfaces."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_geometry_nodes_constant import DEFAULT_INSPECT_LIMIT
from .taxonomy_geometry_nodes_vo import (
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


class IGeometryGraphProtocol(ABC):
    """FR-Geometry-001: Manage Geometry Nodes tree lifecycle, linking, modifier binding, and baking."""

    @abstractmethod
    async def inspect_group(self, group_name: str, limit: int = DEFAULT_INSPECT_LIMIT) -> GeometryNodeGroupVO: ...

    @abstractmethod
    async def create_group(self, group_name: str, object_name: str | None = None) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def set_link(
        self,
        group_name: str,
        from_node: str,
        from_socket: str,
        to_node: str,
        to_socket: str,
    ) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def bind_modifier(
        self,
        object_name: str,
        group_name: str,
        enabled: bool | None = None,
    ) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def bake_modifier(self, request: GeometryGraphRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def instantiate_node_group(self, request: GeometryGraphRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryMeshProtocol(ABC):
    """FR-Geometry-002: Create and configure mesh primitives and topological operations."""

    @abstractmethod
    async def create_mesh_primitive(self, request: GeometryMeshRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_mesh_topology(self, request: GeometryMeshRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryMeshConversionProtocol(ABC):
    """FR-Geometry-003: Convert mesh geometry into curves, points, volumes, or density/SDF grids."""

    @abstractmethod
    async def create_conversion_node(self, request: GeometryMeshConversionRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_conversion_node(self, request: GeometryMeshConversionRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryCurveProtocol(ABC):
    """FR-Geometry-004: Create and configure curve primitives and spline editing nodes."""

    @abstractmethod
    async def create_curve_primitive(self, request: GeometryCurveRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_curve_spline(self, request: GeometryCurveRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryCurveConversionProtocol(ABC):
    """FR-Geometry-005: Convert curve geometry to meshes, points, or grease-pencil representations."""

    @abstractmethod
    async def create_curve_conversion(self, request: GeometryCurveConversionRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_curve_conversion(self, request: GeometryCurveConversionRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryPointsProtocol(ABC):
    """FR-Geometry-006: Create and configure point creation, distribution, and instance nodes."""

    @abstractmethod
    async def create_points_node(self, request: GeometryPointsRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_points_node(self, request: GeometryPointsRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def distribute_points(self, request: GeometryPointsRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryInstanceProtocol(ABC):
    """FR-Geometry-007: Transform, rotate, scale, and cluster instances."""

    @abstractmethod
    async def create_instance_transform(self, request: GeometryInstanceRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_instance_transform(self, request: GeometryInstanceRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryFieldProtocol(ABC):
    """FR-Geometry-008: Read and write geometry fields, attributes, and per-domain data."""

    @abstractmethod
    async def create_field_node(self, request: GeometryFieldRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_field_node(self, request: GeometryFieldRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def query_attribute_metadata(self, request: GeometryFieldRequestVO) -> GeometryNodeGroupVO: ...


class IGeometryTransformProtocol(ABC):
    """FR-Geometry-009: Join, separate, delete, duplicate, and spatially transform geometry."""

    @abstractmethod
    async def join_geometry(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def separate_geometry(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def set_position(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def apply_transform(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryUVProtocol(ABC):
    """FR-Geometry-010: Manipulate UV coordinates and material assignment."""

    @abstractmethod
    async def create_uv_node(self, request: GeometryUVRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_uv_node(self, request: GeometryUVRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def assign_material(self, request: GeometryUVRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryVolumeProtocol(ABC):
    """FR-Geometry-011: Create, convert, and solve volume and SDF grid representations."""

    @abstractmethod
    async def create_volume_node(self, request: GeometryVolumeRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_volume_node(self, request: GeometryVolumeRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def solve_grid(self, request: GeometryVolumeRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryImportProtocol(ABC):
    """FR-Geometry-012: Import external mesh/text/audio data into Geometry Nodes."""

    @abstractmethod
    async def create_import_node(self, request: GeometryImportRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_import_node(self, request: GeometryImportRequestVO) -> GeometryNodeMutationVO: ...


class IGeometrySceneProtocol(ABC):
    """FR-Geometry-013: Reference scene objects, cameras, collections, and viewports."""

    @abstractmethod
    async def create_scene_reference(self, request: GeometrySceneRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_scene_reference(self, request: GeometrySceneRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryGreasePencilProtocol(ABC):
    """FR-Geometry-014: Manage grease-pencil curve conversion and layer operations."""

    @abstractmethod
    async def create_grease_pencil_node(self, request: GeometryGreasePencilRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_grease_pencil_node(self, request: GeometryGreasePencilRequestVO) -> GeometryNodeMutationVO: ...


class IGeometryRoutingProtocol(ABC):
    """FR-Geometry-015: Manage flow control, list operations, and geometry routing nodes."""

    @abstractmethod
    async def create_routing_node(self, request: GeometryRoutingRequestVO) -> GeometryNodeMutationVO: ...

    @abstractmethod
    async def configure_routing_node(self, request: GeometryRoutingRequestVO) -> GeometryNodeMutationVO: ...
