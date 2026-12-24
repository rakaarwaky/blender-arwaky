"""Agent: Modeling orchestrator.

Coordinates all 10 modeling capability executors behind IModelingAggregate,
dispatching requests by VO type and (where needed) by the ``operation`` /
``method`` / ``action`` discriminator carried in the request.
"""

from __future__ import annotations

from modules.modeling.src.contract_modeling_aggregate import IModelingAggregate
from modules.modeling.src.contract_modeling_protocol import (
    IModelingCleanupProtocol,
    IModelingInspectionProtocol,
    IModelingMeshTransformProtocol,
    IModelingModifierProtocol,
    IModelingNormalsProtocol,
    IModelingObjectTransformProtocol,
    IModelingPrimitiveProtocol,
    IModelingTopologyProtocol,
    IModelingUvLayoutProtocol,
    IModelingVertexAttributeProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import (
    MeshCleanupRequestVO,
    MeshInspectionRequestVO,
    MeshInspectionVO,
    MeshNormalsRequestVO,
    MeshTransformRequestVO,
    ModelingCleanupVO,
    ModelingMutationVO,
    ModelingRequestVO,
    ModelingResponseVO,
    ModifierRequestVO,
    ObjectTransformRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
    UvLayoutRequestVO,
    VertexAttributeRequestVO,
)


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingOrchestrator(IModelingAggregate):
    """Orchestrates all modeling FR capabilities (FR-Modeling-001..010)."""

    def __init__(
        self,
        inspection: IModelingInspectionProtocol,
        primitive: IModelingPrimitiveProtocol,
        topology: IModelingTopologyProtocol,
        cleanup: IModelingCleanupProtocol,
        normals: IModelingNormalsProtocol,
        mesh_transform: IModelingMeshTransformProtocol,
        object_transform: IModelingObjectTransformProtocol,
        modifier: IModelingModifierProtocol,
        uv_layout: IModelingUvLayoutProtocol,
        vertex_attribute: IModelingVertexAttributeProtocol,
    ) -> None:
        self._inspection = inspection
        self._primitive = primitive
        self._topology = topology
        self._cleanup = cleanup
        self._normals = normals
        self._mesh_transform = mesh_transform
        self._object_transform = object_transform
        self._modifier = modifier
        self._uv_layout = uv_layout
        self._vertex_attribute = vertex_attribute

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def execute(self, request: ModelingRequestVO) -> ModelingResponseVO:
        """Dispatch a modeling operation by request VO type."""
        if isinstance(request, MeshInspectionRequestVO):
            return await self._inspection.get_statistics(request)
        if isinstance(request, PrimitiveCreationRequestVO):
            return await self._primitive.create_primitive(request)
        if isinstance(request, TopologyEditRequestVO):
            return await self._dispatch_topology(request)
        if isinstance(request, MeshCleanupRequestVO):
            return await self._dispatch_cleanup(request)
        if isinstance(request, MeshNormalsRequestVO):
            return await self._dispatch_normals(request)
        if isinstance(request, MeshTransformRequestVO):
            return await self._dispatch_mesh_transform(request)
        if isinstance(request, ObjectTransformRequestVO):
            return await self._dispatch_object_transform(request)
        if isinstance(request, ModifierRequestVO):
            return await self._dispatch_modifier(request)
        if isinstance(request, UvLayoutRequestVO):
            return await self._dispatch_uv(request)
        if isinstance(request, VertexAttributeRequestVO):
            return await self._dispatch_vertex_attribute(request)
        raise ValueError(f"Unsupported modeling request: {request!r}")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _dispatch_topology(self, request: TopologyEditRequestVO) -> ModelingResponseVO:
        op = request.operation.strip().lower()
        if op == "extrude":
            return await self._topology.extrude(request)
        if op == "inset":
            return await self._topology.inset(request)
        if op == "bevel":
            return await self._topology.bevel(request)
        if op == "subdivide":
            return await self._topology.subdivide(request)
        return await self._topology.bridge_loops(request)

    async def _dispatch_cleanup(self, request: MeshCleanupRequestVO) -> ModelingResponseVO:
        op = request.operation.strip().lower()
        if op == "merge_by_distance":
            return await self._cleanup.merge_by_distance(request)
        if op == "dissolve_degenerate":
            return await self._cleanup.dissolve_degenerate(request)
        if op == "fill_holes":
            return await self._cleanup.fill_holes(request)
        return await self._cleanup.convert_tris_quads(request)

    async def _dispatch_normals(self, request: MeshNormalsRequestVO) -> ModelingResponseVO:
        op = request.operation.strip().lower()
        if op == "recalculate_normals":
            return await self._normals.recalculate_normals(request)
        if op == "flip_normals":
            return await self._normals.flip_normals(request)
        return await self._normals.set_shading(request)

    async def _dispatch_mesh_transform(self, request: MeshTransformRequestVO) -> ModelingResponseVO:
        op = request.operation.strip().lower()
        if op == "transform_geometry":
            return await self._mesh_transform.transform_geometry(request)
        if op == "set_origin":
            return await self._mesh_transform.set_origin(request)
        return await self._mesh_transform.symmetrize_mesh(request)

    async def _dispatch_object_transform(self, request: ObjectTransformRequestVO) -> ModelingResponseVO:
        has_fields = request.location is not None or request.rotation is not None or request.scale is not None
        if has_fields:
            return await self._object_transform.set_object_transform(request)
        return await self._object_transform.apply_transform(request)

    async def _dispatch_modifier(self, request: ModifierRequestVO) -> ModelingResponseVO:
        action = request.action.strip().lower()
        if action == "add":
            return await self._modifier.add_modifier(request)
        if action == "configure":
            return await self._modifier.configure_modifier(request)
        if action == "apply":
            return await self._modifier.apply_modifier(request)
        return await self._modifier.remove_modifier(request)

    async def _dispatch_uv(self, request: UvLayoutRequestVO) -> ModelingResponseVO:
        method = request.method.strip().upper()
        if method == "PACK_ISLANDS":
            return await self._uv_layout.pack_uv_islands(request)
        if method == "CREATE_LAYER":
            return await self._uv_layout.create_uv_layer(request)
        return await self._uv_layout.unwrap_uv(request)

    async def _dispatch_vertex_attribute(self, request: VertexAttributeRequestVO) -> ModelingResponseVO:
        op = request.operation.strip().lower()
        if op == "assign_vertex_weights":
            return await self._vertex_attribute.assign_vertex_weights(request)
        if op == "create_attribute":
            return await self._vertex_attribute.create_attribute(request)
        return await self._vertex_attribute.create_vertex_group(request)

    # ─── IModelingAggregate abstract method implementations ─────────────────

    async def get_statistics(self, request: MeshInspectionRequestVO) -> MeshInspectionVO:
        return await self._inspection.get_statistics(request)

    async def validate_mesh(self, request: MeshInspectionRequestVO) -> MeshInspectionVO:
        return await self._inspection.validate_mesh(request)

    async def create_primitive(self, request: PrimitiveCreationRequestVO) -> ModelingMutationVO:
        return await self._primitive.create_primitive(request)

    async def extrude(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        return await self._topology.extrude(request)

    async def inset(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        return await self._topology.inset(request)

    async def bevel(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        return await self._topology.bevel(request)

    async def subdivide(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        return await self._topology.subdivide(request)

    async def bridge_loops(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        return await self._topology.bridge_loops(request)

    async def merge_by_distance(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        return await self._cleanup.merge_by_distance(request)

    async def dissolve_degenerate(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        return await self._cleanup.dissolve_degenerate(request)

    async def fill_holes(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        return await self._cleanup.fill_holes(request)

    async def convert_tris_quads(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        return await self._cleanup.convert_tris_quads(request)

    async def recalculate_normals(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        return await self._normals.recalculate_normals(request)

    async def flip_normals(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        return await self._normals.flip_normals(request)

    async def set_shading(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        return await self._normals.set_shading(request)

    async def transform_geometry(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        return await self._mesh_transform.transform_geometry(request)

    async def set_origin(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        return await self._mesh_transform.set_origin(request)

    async def symmetrize_mesh(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        return await self._mesh_transform.symmetrize_mesh(request)

    async def set_object_transform(self, request: ObjectTransformRequestVO) -> ModelingMutationVO:
        return await self._object_transform.set_object_transform(request)

    async def apply_transform(self, request: ObjectTransformRequestVO) -> ModelingMutationVO:
        return await self._object_transform.apply_transform(request)

    async def add_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        return await self._modifier.add_modifier(request)

    async def configure_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        return await self._modifier.configure_modifier(request)

    async def apply_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        return await self._modifier.apply_modifier(request)

    async def remove_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        return await self._modifier.remove_modifier(request)

    async def unwrap_uv(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        return await self._uv_layout.unwrap_uv(request)

    async def pack_uv_islands(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        return await self._uv_layout.pack_uv_islands(request)

    async def create_uv_layer(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        return await self._uv_layout.create_uv_layer(request)

    async def create_vertex_group(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        return await self._vertex_attribute.create_vertex_group(request)

    async def assign_vertex_weights(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        return await self._vertex_attribute.assign_vertex_weights(request)

    async def create_attribute(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        return await self._vertex_attribute.create_attribute(request)

    def __repr__(self) -> str:
        return "ModelingOrchestrator()"
