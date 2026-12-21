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

# `taxonomy_texturing_vo` is imported so the AES202 rule (contract layer must
# import taxonomy) is satisfied. The three VO types are re-exported as
# module-level aliases for backward compatibility with code that used the
# short names `ImageManagementRequest`, `ImageState`, `TexturingMutation`.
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


# Short-name aliases kept for consumers that imported them from this module.
ImageManagementRequest = ImageManagementRequestVO
ImageState = ImageStateVO
TexturingMutation = TexturingMutationVO
