"""Texturing taxonomy constants.

Stable domain constants, allowlists, and bounds for texturing operations.
"""

from __future__ import annotations

from typing import Final

# ─── Image Management (FR-Texturing-001) ──────────────────────────────────────
MIN_IMAGE_DIM: Final[int] = 1
MAX_IMAGE_DIM: Final[int] = 16384
MIN_NAME_LEN: Final[int] = 1
MAX_NAME_LEN: Final[int] = 128

VALID_COLOR_SPACES: Final[frozenset[str]] = frozenset({"sRGB", "Non-Color", "Linear", "Raw"})
VALID_IMAGE_TRANSFORM_OPS: Final[frozenset[str]] = frozenset({"FLIP_HORIZONTAL", "FLIP_VERTICAL", "INVERT"})

# ─── Texture Paint (FR-Texturing-002) ─────────────────────────────────────────
VALID_PAINT_SLOT_TYPES: Final[frozenset[str]] = frozenset(
    {
        "BASE_COLOR",
        "SPECULAR",
        "ROUGHNESS",
        "METALLIC",
        "NORMAL",
        "BUMP",
        "EMISSION",
    }
)
MAX_BRUSH_STROKE_POINTS: Final[int] = 1000
MAX_WEIGHT_GRADIENT_POINTS: Final[int] = 2

# ─── Vertex Paint (FR-Texturing-003) ──────────────────────────────────────────
MIN_BLUR_STRENGTH: Final[float] = 0.0
MAX_BLUR_STRENGTH: Final[float] = 1.0
MIN_DIRT_ANGLE: Final[float] = 0.0
MAX_DIRT_ANGLE: Final[float] = 180.0
VALID_VERTEX_ADJUST_OPS: Final[frozenset[str]] = frozenset({"HSV", "LEVELS"})

# ─── Weight Paint (FR-Texturing-004) ──────────────────────────────────────────
MIN_WEIGHT: Final[float] = 0.0
MAX_WEIGHT: Final[float] = 1.0
VALID_WEIGHT_MODES: Final[frozenset[str]] = frozenset({"AUTOMATIC", "ENVELOPES"})

# ─── Procedural Texture (FR-Texturing-005) ────────────────────────────────────
ALLOWED_PROCEDURAL_TEXTURES: Final[frozenset[str]] = frozenset(
    {
        "IMAGE",
        "NOISE",
        "CLOUDS",
        "MARBLE",
        "STUCCI",
        "VORONOI",
        "WOOD",
        "MUSGRAVE",
        "MAGIC",
        "BLEND",
        "DISTORTED_NOISE",
    }
)
MAX_TEXTURE_NODES: Final[int] = 256

# ─── UDIM & Render Slots (FR-Texturing-006) ───────────────────────────────────
MIN_UDIM_TILE: Final[int] = 1001
MAX_UDIM_TILE: Final[int] = 2000
MIN_RENDER_SLOT: Final[int] = 0
MAX_RENDER_SLOT: Final[int] = 32
VALID_RENDER_SLOT_OPS: Final[frozenset[str]] = frozenset({"ADD", "CLEAR", "CYCLE", "SET"})

# ─── Canonical Action Names ───────────────────────────────────────────────────
TEXTURING_ACTIONS: Final[frozenset[str]] = frozenset(
    {
        "create_image",
        "open_image",
        "resize_image",
        "reload_image",
        "transform_image",
        "add_paint_slot",
        "apply_texture_paint",
        "project_image_paint",
        "set_vertex_color",
        "smooth_vertex_color",
        "bake_vertex_dirt",
        "adjust_vertex_color",
        "set_weight",
        "apply_weight_gradient",
        "assign_weights_from_bones",
        "create_texture",
        "configure_texture_nodes",
        "add_udim_tile",
        "remove_udim_tile",
        "manage_render_slot",
    }
)
