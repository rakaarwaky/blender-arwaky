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

from collections.abc import Awaitable, Callable

from modules.sculpting.src.contract_sculpting_aggregate import ISculptingAggregate
from modules.sculpting.src.contract_sculpting_protocol import (
    ISculptingBrushProtocol,
    ISculptingDyntopoProtocol,
    ISculptingFaceSetProtocol,
    ISculptingMaskProtocol,
    ISculptingModeProtocol,
    ISculptingRemeshProtocol,
)
from modules.sculpting.src.taxonomy_sculpting_code_builder_support import SCULPT_ACTION_VO_TYPES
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
        """Unified FRD dispatch entry point for all 20 sculpting actions.

        The action-name → VO-type mapping is derived from
        ``SCULPT_ACTION_VO_TYPES`` so a single table keeps the orchestrator,
        CLI router, and dispatcher schemas in sync.
        """
        expected_type: type | None = SCULPT_ACTION_VO_TYPES.get(action_name)
        if expected_type is None or not isinstance(request, expected_type):
            raise ValueError(f"Unknown sculpting action or invalid request VO: {action_name}")
        method: Callable[[object], Awaitable[SculptingMutationVO]] = getattr(self, action_name)
        return await method(request)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "SculptingOrchestrator()"
