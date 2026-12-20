"""Agent: Sculpting feature orchestrator.

Coordinates sculpting capabilities through contracts only.

Agent layer:
- orchestration only
- zero I/O
- zero business logic
- zero domain computation
- depends only on contracts and taxonomy
"""

from __future__ import annotations

from modules.sculpting.src.contract_sculpting_aggregate import ISculptingAggregate
from modules.sculpting.src.contract_sculpting_protocol import (
    ISculptingBrushProtocol,
    ISculptingDyntopoProtocol,
    ISculptingFaceSetProtocol,
    ISculptingMaskProtocol,
    ISculptingModeProtocol,
    ISculptingRemeshProtocol,
)
from modules.sculpting.src.taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptingMutationVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokeRequestVO,
)


class SculptingOrchestrator(ISculptingAggregate):
    """Orchestrates all six sculpting subsystem capabilities."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        mode: ISculptingModeProtocol,
        brush: ISculptingBrushProtocol,
        dyntopo: ISculptingDyntopoProtocol,
        remesh: ISculptingRemeshProtocol,
        mask: ISculptingMaskProtocol,
        face_set: ISculptingFaceSetProtocol,
    ) -> None:
        self._mode = mode
        self._brush = brush
        self._dyntopo = dyntopo
        self._remesh = remesh
        self._mask = mask
        self._face_set = face_set

    # ─── Block 2: Module Contract ───
    async def set_sculpt_mode(self, request: SculptModeRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-001: delegate to sculpt mode capability."""
        return await self._mode.set_sculpt_mode(request)

    async def symmetrize_sculpt(self, request: SculptModeRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-001: delegate to sculpt mode capability."""
        return await self._mode.symmetrize_sculpt(request)

    async def set_pivot_position(self, request: SculptModeRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-001: delegate to sculpt mode capability."""
        return await self._mode.set_pivot_position(request)

    async def apply_brush_stroke(self, request: SculptStrokeRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-002: delegate to sculpt brush capability."""
        return await self._brush.apply_brush_stroke(request)

    async def apply_mesh_filter(self, request: SculptStrokeRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-002: delegate to sculpt brush capability."""
        return await self._brush.apply_mesh_filter(request)

    async def apply_cloth_filter(self, request: SculptStrokeRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-002: delegate to sculpt brush capability."""
        return await self._brush.apply_cloth_filter(request)

    async def configure_dyntopo(self, request: DyntopoRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-003: delegate to dyntopo capability."""
        return await self._dyntopo.configure_dyntopo(request)

    async def flood_fill_dyntopo(self, request: DyntopoRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-003: delegate to dyntopo capability."""
        return await self._dyntopo.flood_fill_dyntopo(request)

    async def configure_multires(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-004: delegate to remesh capability."""
        return await self._remesh.configure_multires(request)

    async def subdivide_multires(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-004: delegate to remesh capability."""
        return await self._remesh.subdivide_multires(request)

    async def voxel_remesh(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-004: delegate to remesh capability."""
        return await self._remesh.voxel_remesh(request)

    async def quad_remesh(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-004: delegate to remesh capability."""
        return await self._remesh.quad_remesh(request)

    async def init_mask(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-005: delegate to sculpt mask capability."""
        return await self._mask.init_mask(request)

    async def filter_mask(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-005: delegate to sculpt mask capability."""
        return await self._mask.filter_mask(request)

    async def mask_from_cavity(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-005: delegate to sculpt mask capability."""
        return await self._mask.mask_from_cavity(request)

    async def extract_masked_mesh(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-005: delegate to sculpt mask capability."""
        return await self._mask.extract_masked_mesh(request)

    async def init_face_sets(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-006: delegate to face set capability."""
        return await self._face_set.init_face_sets(request)

    async def create_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-006: delegate to face set capability."""
        return await self._face_set.create_face_set(request)

    async def edit_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-006: delegate to face set capability."""
        return await self._face_set.edit_face_set(request)

    async def extract_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """FR-Sculpting-006: delegate to face set capability."""
        return await self._face_set.extract_face_set(request)

    async def execute(self, action_name: str, request: object) -> SculptingMutationVO:
        """Unified FRD dispatch entry point for all 20 sculpting actions."""
        if action_name == "set_sculpt_mode" and isinstance(request, SculptModeRequestVO):
            return await self.set_sculpt_mode(request)
        if action_name == "symmetrize_sculpt" and isinstance(request, SculptModeRequestVO):
            return await self.symmetrize_sculpt(request)
        if action_name == "set_pivot_position" and isinstance(request, SculptModeRequestVO):
            return await self.set_pivot_position(request)
        if action_name == "apply_brush_stroke" and isinstance(request, SculptStrokeRequestVO):
            return await self.apply_brush_stroke(request)
        if action_name == "apply_mesh_filter" and isinstance(request, SculptStrokeRequestVO):
            return await self.apply_mesh_filter(request)
        if action_name == "apply_cloth_filter" and isinstance(request, SculptStrokeRequestVO):
            return await self.apply_cloth_filter(request)
        if action_name == "configure_dyntopo" and isinstance(request, DyntopoRequestVO):
            return await self.configure_dyntopo(request)
        if action_name == "flood_fill_dyntopo" and isinstance(request, DyntopoRequestVO):
            return await self.flood_fill_dyntopo(request)
        if action_name == "configure_multires" and isinstance(request, SculptRemeshRequestVO):
            return await self.configure_multires(request)
        if action_name == "subdivide_multires" and isinstance(request, SculptRemeshRequestVO):
            return await self.subdivide_multires(request)
        if action_name == "voxel_remesh" and isinstance(request, SculptRemeshRequestVO):
            return await self.voxel_remesh(request)
        if action_name == "quad_remesh" and isinstance(request, SculptRemeshRequestVO):
            return await self.quad_remesh(request)
        if action_name == "init_mask" and isinstance(request, SculptMaskRequestVO):
            return await self.init_mask(request)
        if action_name == "filter_mask" and isinstance(request, SculptMaskRequestVO):
            return await self.filter_mask(request)
        if action_name == "mask_from_cavity" and isinstance(request, SculptMaskRequestVO):
            return await self.mask_from_cavity(request)
        if action_name == "extract_masked_mesh" and isinstance(request, SculptMaskRequestVO):
            return await self.extract_masked_mesh(request)
        if action_name == "init_face_sets" and isinstance(request, FaceSetRequestVO):
            return await self.init_face_sets(request)
        if action_name == "create_face_set" and isinstance(request, FaceSetRequestVO):
            return await self.create_face_set(request)
        if action_name == "edit_face_set" and isinstance(request, FaceSetRequestVO):
            return await self.edit_face_set(request)
        if action_name == "extract_face_set" and isinstance(request, FaceSetRequestVO):
            return await self.extract_face_set(request)
        raise ValueError(f"Unknown sculpting action or invalid request VO: {action_name}")

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "SculptingOrchestrator()"
