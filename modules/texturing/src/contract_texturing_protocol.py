"""Texturing domain contract: protocol interfaces (ABCs)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_texturing_vo import (
    ImageManagementRequestVO,
    ImageStateVO,
    ProceduralTextureRequestVO,
    TexturePaintRequestVO,
    TexturingMutationVO,
    UdimTileRequestVO,
    VertexPaintRequestVO,
    WeightPaintRequestVO,
)


class ITexturingImageProtocol(ABC):
    """FR-Texturing-001: Image management protocol."""

    @abstractmethod
    async def create_image(self, request: ImageManagementRequestVO) -> ImageStateVO: ...

    @abstractmethod
    async def open_image(self, request: ImageManagementRequestVO) -> ImageStateVO: ...

    @abstractmethod
    async def resize_image(self, request: ImageManagementRequestVO) -> ImageStateVO: ...

    @abstractmethod
    async def reload_image(self, request: ImageManagementRequestVO) -> ImageStateVO: ...

    @abstractmethod
    async def transform_image(self, request: ImageManagementRequestVO) -> ImageStateVO: ...


class ITexturingPaintProtocol(ABC):
    """FR-Texturing-002: Texture paint protocol."""

    @abstractmethod
    async def add_paint_slot(self, request: TexturePaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def apply_texture_paint(self, request: TexturePaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def project_image_paint(self, request: TexturePaintRequestVO) -> TexturingMutationVO: ...


class ITexturingVertexPaintProtocol(ABC):
    """FR-Texturing-003: Vertex paint protocol."""

    @abstractmethod
    async def set_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def smooth_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def bake_vertex_dirt(self, request: VertexPaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def adjust_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO: ...


class ITexturingWeightPaintProtocol(ABC):
    """FR-Texturing-004: Weight paint protocol."""

    @abstractmethod
    async def set_weight(self, request: WeightPaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def apply_weight_gradient(self, request: WeightPaintRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def assign_weights_from_bones(self, request: WeightPaintRequestVO) -> TexturingMutationVO: ...


class ITexturingProceduralProtocol(ABC):
    """FR-Texturing-005: Procedural texture protocol."""

    @abstractmethod
    async def create_texture(self, request: ProceduralTextureRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def configure_texture_nodes(self, request: ProceduralTextureRequestVO) -> TexturingMutationVO: ...


class ITexturingUdimProtocol(ABC):
    """FR-Texturing-006: UDIM & render slot protocol."""

    @abstractmethod
    async def add_udim_tile(self, request: UdimTileRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def remove_udim_tile(self, request: UdimTileRequestVO) -> TexturingMutationVO: ...

    @abstractmethod
    async def manage_render_slot(self, request: UdimTileRequestVO) -> TexturingMutationVO: ...
