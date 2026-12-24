"""Modeling domain contract: protocol interfaces (ABCs).

Defines all 10 capability protocols for FR-Modeling-001 through FR-Modeling-010,
plus the local structural protocol for Blender code execution.

Note: Part A implements FR-Modeling-001..005; FR-Modeling-006..010 are
implemented in Part B.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Protocol, runtime_checkable

from .taxonomy_modeling_vo import (
    MeshCleanupRequestVO,
    MeshInspectionRequestVO,
    MeshInspectionVO,
    MeshNormalsRequestVO,
    MeshTransformRequestVO,
    ModelingCleanupVO,
    ModelingMutationVO,
    ModifierRequestVO,
    ObjectTransformRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
    UvLayoutRequestVO,
    VertexAttributeRequestVO,
)


@runtime_checkable
class IBlenderCodeExecutorProtocol(Protocol):
    """Structural protocol for async Blender Python code execution."""

    async def execute_blender_code(self, code: str) -> Any:
        """Execute a Blender Python script and return the raw gateway payload."""
        ...


class IModelingInspectionProtocol(ABC):
    """Protocol for FR-Modeling-001: Mesh Inspection."""

    @abstractmethod
    async def get_statistics(self, request: MeshInspectionRequestVO) -> MeshInspectionVO:
        """Inspect mesh topology statistics and bounds."""
        ...

    @abstractmethod
    async def validate_mesh(self, request: MeshInspectionRequestVO) -> MeshInspectionVO:
        """Validate mesh geometry integrity."""
        ...


class IModelingPrimitiveProtocol(ABC):
    """Protocol for FR-Modeling-002: Primitive Creation."""

    @abstractmethod
    async def create_primitive(self, request: PrimitiveCreationRequestVO) -> ModelingMutationVO:
        """Create a bounded mesh or scene primitive."""
        ...


class IModelingTopologyProtocol(ABC):
    """Protocol for FR-Modeling-003: Topology."""

    @abstractmethod
    async def extrude(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Extrude selected mesh elements."""
        ...

    @abstractmethod
    async def inset(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Inset selected faces."""
        ...

    @abstractmethod
    async def bevel(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Bevel selected edges or vertices."""
        ...

    @abstractmethod
    async def subdivide(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Subdivide selected mesh elements."""
        ...

    @abstractmethod
    async def bridge_loops(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Bridge selected edge loops."""
        ...


class IModelingCleanupProtocol(ABC):
    """Protocol for FR-Modeling-004: Mesh Cleanup."""

    @abstractmethod
    async def merge_by_distance(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Merge duplicate vertices within merge distance."""
        ...

    @abstractmethod
    async def dissolve_degenerate(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Dissolve degenerate edges and faces."""
        ...

    @abstractmethod
    async def fill_holes(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Fill holes in mesh geometry."""
        ...

    @abstractmethod
    async def convert_tris_quads(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Convert triangles to quads or quads to triangles."""
        ...


class IModelingNormalsProtocol(ABC):
    """Protocol for FR-Modeling-005: Normals."""

    @abstractmethod
    async def recalculate_normals(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        """Recalculate mesh face normals consistently."""
        ...

    @abstractmethod
    async def flip_normals(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        """Flip mesh face normals."""
        ...

    @abstractmethod
    async def set_shading(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        """Configure smooth or flat shading and optional auto-smooth angle."""
        ...


class IModelingMeshTransformProtocol(ABC):
    """Protocol for FR-Modeling-006: Mesh Transform."""

    @abstractmethod
    async def transform_geometry(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        """Apply edit-mode geometry transforms."""
        ...

    @abstractmethod
    async def set_origin(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        """Align object origin relative to mesh geometry or cursor."""
        ...

    @abstractmethod
    async def symmetrize_mesh(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        """Symmetrize mesh geometry along an axis."""
        ...


class IModelingObjectTransformProtocol(ABC):
    """Protocol for FR-Modeling-007: Object Transform."""

    @abstractmethod
    async def set_object_transform(self, request: ObjectTransformRequestVO) -> ModelingMutationVO:
        """Set object-level location, rotation, and scale."""
        ...

    @abstractmethod
    async def apply_transform(self, request: ObjectTransformRequestVO) -> ModelingMutationVO:
        """Apply object-level transforms to mesh data."""
        ...


class IModelingModifierProtocol(ABC):
    """Protocol for FR-Modeling-008: Modifier."""

    @abstractmethod
    async def add_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Add a bounded modifier to an object."""
        ...

    @abstractmethod
    async def configure_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Configure parameters on an existing modifier."""
        ...

    @abstractmethod
    async def apply_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Apply an existing modifier to mesh data."""
        ...

    @abstractmethod
    async def remove_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Remove an existing modifier from an object."""
        ...


class IModelingUvLayoutProtocol(ABC):
    """Protocol for FR-Modeling-009: UV Layout."""

    @abstractmethod
    async def unwrap_uv(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        """Unwrap or project UV coordinates."""
        ...

    @abstractmethod
    async def pack_uv_islands(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        """Pack UV islands with bounded margin."""
        ...

    @abstractmethod
    async def create_uv_layer(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        """Create or ensure a UV map layer on a mesh."""
        ...


class IModelingVertexAttributeProtocol(ABC):
    """Protocol for FR-Modeling-010: Vertex Attribute."""

    @abstractmethod
    async def create_vertex_group(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        """Create a vertex group on a mesh object."""
        ...

    @abstractmethod
    async def assign_vertex_weights(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        """Assign bounded weights to vertex indices in a vertex group."""
        ...

    @abstractmethod
    async def create_attribute(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        """Create a generic mesh attribute with validated domain and data type."""
        ...
