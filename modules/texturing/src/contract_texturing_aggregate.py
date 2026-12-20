"""Texturing domain contract: aggregate facade.

FR-Texturing-001..006:
Image management, texture paint, vertex paint, weight paint,
procedural textures, and UDIM / render slots.
"""

from __future__ import annotations

from .contract_texturing_protocol import (
    ITexturingImageProtocol,
    ITexturingPaintProtocol,
    ITexturingProceduralProtocol,
    ITexturingUdimProtocol,
    ITexturingVertexPaintProtocol,
    ITexturingWeightPaintProtocol,
)
from .taxonomy_texturing_vo import (
    ImageManagementRequestVO,
    ImageStateVO,
    TexturingMutationVO,
)


class ITexturingAggregate(
    ITexturingImageProtocol,
    ITexturingPaintProtocol,
    ITexturingVertexPaintProtocol,
    ITexturingWeightPaintProtocol,
    ITexturingProceduralProtocol,
    ITexturingUdimProtocol,
):
    """Facade for texturing feature behavior."""


ImageManagementRequest = ImageManagementRequestVO
ImageState = ImageStateVO
TexturingMutation = TexturingMutationVO
