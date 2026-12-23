"""Texturing value objects shared across AES layers."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ImageManagementRequestVO:
    """Request VO for FR-Texturing-001 image management operations."""

    name: str = ""
    filepath: str | None = None
    width: int = 1024
    height: int = 1024
    color_space: str = "sRGB"
    operation: str = "CREATE"


@dataclass(frozen=True)
class ImageStateVO:
    """Response VO representing an image data-block state."""

    name: str
    width: int
    height: int
    channels: int = 4
    color_space: str = "sRGB"
    changed: bool = True
    filepath: str | None = None
    message: str = ""


@dataclass(frozen=True)
class TexturePaintRequestVO:
    """Request VO for FR-Texturing-002 texture paint operations."""

    object_name: str
    slot_type: str = "BASE_COLOR"
    width: int = 1024
    height: int = 1024
    color: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)
    stroke_points: tuple[tuple[float, float, float], ...] = field(default_factory=tuple)
    image_name: str | None = None


@dataclass(frozen=True)
class VertexPaintRequestVO:
    """Request VO for FR-Texturing-003 vertex paint operations."""

    object_name: str
    layer_name: str = "Attribute"
    operation: str = "SET"
    color: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)
    blur_strength: float = 0.5
    dirt_angle: float = 180.0
    hue: float = 0.5
    saturation: float = 1.0
    value: float = 1.0


@dataclass(frozen=True)
class WeightPaintRequestVO:
    """Request VO for FR-Texturing-004 weight paint operations."""

    object_name: str
    vertex_group: str
    weight: float = 1.0
    operation: str = "SET"
    gradient_points: tuple[tuple[float, float], ...] = field(default_factory=tuple)
    mode: str = "AUTOMATIC"


@dataclass(frozen=True)
class ProceduralTextureRequestVO:
    """Request VO for FR-Texturing-005 procedural texture operations."""

    texture_name: str
    texture_type: str = "NOISE"
    node_specs: tuple[dict[str, object], ...] = field(default_factory=tuple)
    parameters: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class UdimTileRequestVO:
    """Request VO for FR-Texturing-006 UDIM and render slot operations."""

    image_name: str
    tile_number: int = 1001
    width: int = 1024
    height: int = 1024
    slot_index: int = 0
    operation: str = "ADD"


@dataclass(frozen=True)
class TexturingMutationVO:
    """Response VO for texturing mutations."""

    changed: bool
    target_name: str = ""
    reference: str | None = None
    message: str = ""
