"""Shading domain value objects for material, slot, graph, surface, and light linking."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MaterialManagementRequestVO:
    """Request VO for FR-Shading-001 material data-block management."""

    operation: str
    material_name: str = ""
    source_name: str | None = None
    limit: int = 100


@dataclass(frozen=True)
class MaterialSlotRequestVO:
    """Request VO for FR-Shading-002 object material slot and face assignment."""

    operation: str
    object_name: str
    material_name: str = ""
    slot_index: int | None = None
    face_indices: tuple[int, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class ShaderGraphRequestVO:
    """Request VO for FR-Shading-003 shader node graph inspection and mutation."""

    operation: str
    material_name: str
    node_type: str | None = None
    node_name: str | None = None
    from_node: str | None = None
    from_socket: str | None = None
    to_node: str | None = None
    to_socket: str | None = None
    limit: int = 100


@dataclass(frozen=True)
class SurfaceBsdfRequestVO:
    """Request VO for FR-Shading-004 surface BSDF and emission shader configuration."""

    operation: str
    material_name: str
    base_color: tuple[float, float, float, float] | None = None
    metallic: float | None = None
    roughness: float | None = None
    ior: float | None = None
    transmission_weight: float | None = None
    emission_color: tuple[float, float, float, float] | None = None
    emission_strength: float | None = None


@dataclass(frozen=True)
class LightLinkingRequestVO:
    """Request VO for FR-Shading-005 receiver/blocker light linking."""

    operation: str
    light_name: str
    target_name: str | None = None
    role: str = "RECEIVER"
    link_state: str = "INCLUDE"


@dataclass(frozen=True)
class MaterialStateVO:
    """Response VO for material inspection and listing."""

    materials: tuple[dict[str, object], ...] = field(default_factory=tuple)
    count: int = 0
    material_name: str | None = None
    use_nodes: bool = True
    changed: bool = False
    message: str = ""


@dataclass(frozen=True)
class ShaderGraphStateVO:
    """Response VO for shader node graph inspection."""

    material_name: str
    nodes: tuple[dict[str, object], ...] = field(default_factory=tuple)
    links: tuple[dict[str, object], ...] = field(default_factory=tuple)
    node_count: int = 0
    message: str = ""


@dataclass(frozen=True)
class ShadingMutationVO:
    """Response VO for shading mutations across all 5 FRs."""

    target_name: str
    material_name: str | None = None
    operation: str = ""
    changed: bool = True
    slot_index: int | None = None
    details: dict[str, object] = field(default_factory=dict)
    message: str = ""


ShadingOperationRequest = (
    MaterialManagementRequestVO
    | MaterialSlotRequestVO
    | ShaderGraphRequestVO
    | SurfaceBsdfRequestVO
    | LightLinkingRequestVO
)

ShadingOperationResult = MaterialStateVO | ShaderGraphStateVO | ShadingMutationVO
