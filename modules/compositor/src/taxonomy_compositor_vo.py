"""Compositor value objects shared across AES layers."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CompositorNodeVO:
    name: str
    node_type: str
    inputs: tuple[str, ...] = field(default_factory=tuple)
    outputs: tuple[str, ...] = field(default_factory=tuple)
    metadata: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class CompositorLinkVO:
    from_node: str
    from_socket: str
    to_node: str
    to_socket: str


@dataclass(frozen=True)
class CompositorGraphVO:
    use_nodes: bool
    nodes: tuple[CompositorNodeVO, ...] = field(default_factory=tuple)
    links: tuple[CompositorLinkVO, ...] = field(default_factory=tuple)
    effects: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class CompositorMutationVO:
    changed: bool
    node_name: str | None = None
    use_nodes: bool | None = None
    message: str = ""
    warnings: tuple[str, ...] = field(default_factory=tuple)
    output_path: str | None = None
    active_format: str | None = None
    item_count: int = 0
    metadata: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class CompositorInputRequestVO:
    """FR-Compositor-001 request VO for input nodes and metadata."""

    operation: str = "create"
    node_type: str = "CompositorNodeRGB"
    node_name: str | None = None
    asset_path: str | None = None
    datablock_name: str | None = None
    frame_start: int | None = None
    frame_end: int | None = None
    color: tuple[float, float, float, float] | None = None
    limit: int = 100


@dataclass(frozen=True)
class CompositorOutputRequestVO:
    """FR-Compositor-002 request VO for output files, viewer, and frames cache."""

    operation: str = "configure_output_file"
    node_type: str = "CompositorNodeOutputFile"
    node_name: str | None = None
    base_path: str | None = None
    file_format: str = "PNG"
    color_mode: str = "RGBA"
    items: tuple[dict[str, object], ...] = field(default_factory=tuple)
    set_active: bool = True
    use_alpha: bool = True
    use_compositor_frames_cache: bool | None = None


@dataclass(frozen=True)
class CompositorColorRequestVO:
    """FR-Compositor-003 request VO for color grading and conversion nodes."""

    operation: str = "create"
    node_type: str = "CompositorNodeBrightContrast"
    node_name: str | None = None
    exposure: float | None = None
    gamma: float | None = None
    bright: float | None = None
    contrast: float | None = None
    lift: tuple[float, float, float] | None = None
    gamma_rgb: tuple[float, float, float] | None = None
    gain: tuple[float, float, float] | None = None
    from_interop_id: str | None = None
    to_interop_id: str | None = None
    color_mode: str | None = None
    factor: float | None = None
    premul_mode: str | None = None


@dataclass(frozen=True)
class CompositorFxRequestVO:
    """FR-Compositor-004 request VO for filter, blur, glare, and denoise nodes."""

    operation: str = "create"
    node_type: str = "CompositorNodeBlur"
    node_name: str | None = None
    size_x: float | None = None
    size_y: float | None = None
    iterations: int | None = None
    filter_type: str | None = None
    glare_type: str | None = None
    quality: str | None = None
    threshold: float | None = None
    mix: float | None = None
    f_stop: float | None = None
    z_scale: float | None = None


@dataclass(frozen=True)
class CompositorMaskRequestVO:
    """FR-Compositor-005 request VO for mask data blocks and matte/keying nodes."""

    operation: str = "create_matte_node"
    node_type: str = "CompositorNodeBoxMask"
    node_name: str | None = None
    mask_name: str | None = None
    layer_name: str = "MaskLayer"
    points: tuple[tuple[float, float], ...] = field(default_factory=tuple)
    index: int | None = None
    matte_id: str | None = None
    layer: str | None = None
    view: str | None = None
    key_color: tuple[float, float, float, float] | None = None
    threshold: float | None = None


@dataclass(frozen=True)
class CompositorTransformRequestVO:
    """FR-Compositor-006 request VO for spatial transform, crop, and tracking nodes."""

    operation: str = "create"
    node_type: str = "CompositorNodeTransform"
    node_name: str | None = None
    translate_x: float | None = None
    translate_y: float | None = None
    angle: float | None = None
    scale_x: float | None = None
    scale_y: float | None = None
    filter_type: str | None = None
    min_x: float | None = None
    max_x: float | None = None
    min_y: float | None = None
    max_y: float | None = None
    clip_name: str | None = None
    plane_track_name: str | None = None
    data_type: str | None = None
    reference_dimension: str | None = None


@dataclass(frozen=True)
class CompositorGraphRequestVO:
    """FR-Compositor-007 request VO for graph inspection, links, effects, and groups."""

    operation: str = "inspect"
    limit: int = 100
    use_nodes: bool = True
    node_type: str | None = None
    node_name: str | None = None
    from_node: str | None = None
    from_socket: str | None = None
    to_node: str | None = None
    to_socket: str | None = None
    effect_operation: str | None = None
    effect_name: str | None = None
    node_tree_name: str | None = None
    target_index: int | None = None
    custom_group: bool = False
    allow_in_effect: bool = False


@dataclass(frozen=True)
class CompositorRoutingRequestVO:
    """FR-Compositor-008 request VO for switch, split, view, normal, and track routing."""

    operation: str = "create"
    node_type: str = "CompositorNodeSwitch"
    node_name: str | None = None
    check: bool | None = None
    axis: str | None = None
    factor: float | None = None
    view_name: str | None = None
    normal: tuple[float, float, float] | None = None
    clip_name: str | None = None
    track_name: str | None = None


CompositorRequestVO = (
    CompositorInputRequestVO
    | CompositorOutputRequestVO
    | CompositorColorRequestVO
    | CompositorFxRequestVO
    | CompositorMaskRequestVO
    | CompositorTransformRequestVO
    | CompositorGraphRequestVO
    | CompositorRoutingRequestVO
)

CompositorResponseVO = CompositorGraphVO | CompositorMutationVO
