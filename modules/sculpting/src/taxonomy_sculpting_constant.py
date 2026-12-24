"""Sculpting taxonomy constants."""

from __future__ import annotations

# FR-Sculpting-001: Sculpt Mode & Symmetry
VALID_SYMMETRY_DIRECTIONS: frozenset[str] = frozenset(
    {
        "POSITIVE_X",
        "NEGATIVE_X",
        "POSITIVE_Y",
        "NEGATIVE_Y",
        "POSITIVE_Z",
        "NEGATIVE_Z",
    }
)

VALID_PIVOT_MODES: frozenset[str] = frozenset(
    {
        "ORIGIN",
        "UNMASKED",
        "BORDER",
        "ACTIVE",
        "SURFACE",
    }
)

# FR-Sculpting-002: Brush Stroke & Filters
VALID_BRUSH_TYPES: frozenset[str] = frozenset(
    {
        "DRAW",
        "CLAY",
        "CLAY_STRIPS",
        "CREASE",
        "SMOOTH",
        "FLATTEN",
        "GRAB",
        "INFLATE",
        "PINCH",
        "SNAKE_HOOK",
    }
)

VALID_MESH_FILTER_TYPES: frozenset[str] = frozenset(
    {
        "SMOOTH",
        "SCALE",
        "INFLATE",
        "SPHERE",
        "RANDOM",
        "RELAX",
        "SURFACE_SMOOTH",
    }
)

VALID_CLOTH_FILTER_TYPES: frozenset[str] = frozenset(
    {
        "GRAVITY",
        "INFLATE",
        "EXPAND",
        "PINCH",
        "SCALE",
    }
)

MIN_BRUSH_RADIUS: float = 1.0
MAX_BRUSH_RADIUS: float = 500.0
MIN_BRUSH_STRENGTH: float = 0.0
MAX_BRUSH_STRENGTH: float = 5.0
MIN_FILTER_STRENGTH: float = -10.0
MAX_FILTER_STRENGTH: float = 10.0
MAX_STROKE_POINTS: int = 1000
MIN_STROKE_PRESSURE: float = 0.0
MAX_STROKE_PRESSURE: float = 1.0

# FR-Sculpting-003: Dynamic Topology
VALID_DYNTOPO_REFINE_METHODS: frozenset[str] = frozenset(
    {
        "SUBDIVIDE",
        "COLLAPSE",
        "SUBDIVIDE_COLLAPSE",
    }
)

VALID_DYNTOPO_TYPE_METHODS: frozenset[str] = frozenset(
    {
        "RELATIVE",
        "CONSTANT",
        "BRUSH",
        "MANUAL",
    }
)

MIN_DYNTOPO_DETAIL_SIZE: float = 0.1
MAX_DYNTOPO_DETAIL_SIZE: float = 500.0

# FR-Sculpting-004: Multiresolution & Remesh
MIN_MULTIRES_LEVELS: int = 0
MAX_MULTIRES_LEVELS: int = 6
MIN_VOXEL_SIZE: float = 0.001
MAX_VOXEL_SIZE: float = 10.0
MIN_QUAD_TARGET_FACES: int = 100
MAX_QUAD_TARGET_FACES: int = 500_000

# FR-Sculpting-005: Sculpt Mask
VALID_MASK_INIT_MODES: frozenset[str] = frozenset(
    {
        "RANDOM_PER_VERTEX",
        "RANDOM_PER_FACE_SET",
        "RANDOM_PER_LOOSE_PART",
    }
)

VALID_MASK_FILTER_TYPES: frozenset[str] = frozenset(
    {
        "SMOOTH",
        "SHARPEN",
        "GROW",
        "SHRINK",
        "CONTRAST_INCREASE",
        "CONTRAST_DECREASE",
    }
)

MIN_MASK_ITERATIONS: int = 1
MAX_MASK_ITERATIONS: int = 50
MIN_MASK_THRESHOLD: float = 0.0
MAX_MASK_THRESHOLD: float = 1.0

# FR-Sculpting-006: Face Sets
VALID_FACE_SET_INIT_MODES: frozenset[str] = frozenset(
    {
        "LOOSE_PARTS",
        "MATERIALS",
        "NORMALS",
        "UV_SEAMS",
        "CREASE",
        "BEVEL_WEIGHT",
        "FACE_SET_BOUNDARIES",
    }
)

VALID_FACE_SET_EDIT_MODES: frozenset[str] = frozenset(
    {
        "GROW",
        "SHRINK",
        "DELETE_GEOMETRY",
        "FAIR_POSITIONS",
        "FAIR_TANGENCY",
    }
)

MIN_FACE_SET_STRENGTH: float = 0.0
MAX_FACE_SET_STRENGTH: float = 1.0
