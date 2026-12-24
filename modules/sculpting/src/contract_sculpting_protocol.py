"""Sculpting domain contract: protocol interfaces (ABCs).

FR-Sculpting-001: ISculptingModeProtocol
FR-Sculpting-002: ISculptingBrushProtocol
FR-Sculpting-003: ISculptingDyntopoProtocol
FR-Sculpting-004: ISculptingRemeshProtocol
FR-Sculpting-005: ISculptingMaskProtocol
FR-Sculpting-006: ISculptingFaceSetProtocol
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptingMutationVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokeRequestVO,
)


class ISculptingModeProtocol(ABC):
    """FR-Sculpting-001: Sculpt mode, symmetry, and pivot configuration."""

    @abstractmethod
    async def set_sculpt_mode(self, request: SculptModeRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def symmetrize_sculpt(self, request: SculptModeRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def set_pivot_position(self, request: SculptModeRequestVO) -> SculptingMutationVO: ...


class ISculptingBrushProtocol(ABC):
    """FR-Sculpting-002: Brush strokes and mesh/cloth filters."""

    @abstractmethod
    async def apply_brush_stroke(self, request: SculptStrokeRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def apply_mesh_filter(self, request: SculptStrokeRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def apply_cloth_filter(self, request: SculptStrokeRequestVO) -> SculptingMutationVO: ...


class ISculptingDyntopoProtocol(ABC):
    """FR-Sculpting-003: Dynamic Topology configuration and flood fill."""

    @abstractmethod
    async def configure_dyntopo(self, request: DyntopoRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def flood_fill_dyntopo(self, request: DyntopoRequestVO) -> SculptingMutationVO: ...


class ISculptingRemeshProtocol(ABC):
    """FR-Sculpting-004: Multiresolution and voxel/quad remeshing."""

    @abstractmethod
    async def configure_multires(self, request: SculptRemeshRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def subdivide_multires(self, request: SculptRemeshRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def voxel_remesh(self, request: SculptRemeshRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def quad_remesh(self, request: SculptRemeshRequestVO) -> SculptingMutationVO: ...


class ISculptingMaskProtocol(ABC):
    """FR-Sculpting-005: Sculpt mask initialization, filtering, cavity, and extraction."""

    @abstractmethod
    async def init_mask(self, request: SculptMaskRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def filter_mask(self, request: SculptMaskRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def mask_from_cavity(self, request: SculptMaskRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def extract_masked_mesh(self, request: SculptMaskRequestVO) -> SculptingMutationVO: ...


class ISculptingFaceSetProtocol(ABC):
    """FR-Sculpting-006: Sculpt face set creation, initialization, editing, and extraction."""

    @abstractmethod
    async def init_face_sets(self, request: FaceSetRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def create_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def edit_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO: ...

    @abstractmethod
    async def extract_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO: ...
