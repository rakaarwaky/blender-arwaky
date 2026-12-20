"""Modeling taxonomy constants.

Stable domain constants, bounded limits, allowlists, and event names
for FR-Modeling-001 through FR-Modeling-010.
"""

from __future__ import annotations

from typing import Final

# ─── FR-Modeling-001: Mesh Inspection ────────────────────────────────────────
MIN_INSPECTION_LIMIT: Final[int] = 1
MAX_INSPECTION_LIMIT: Final[int] = 1000
DEFAULT_INSPECTION_LIMIT: Final[int] = 100

# ─── FR-Modeling-002: Primitive Creation ─────────────────────────────────────
ALLOWED_PRIMITIVE_TYPES: Final[frozenset[str]] = frozenset(
    {
        "CUBE",
        "SPHERE",
        "CYLINDER",
        "CONE",
        "TORUS",
        "PLANE",
        "GRID",
        "CIRCLE",
        "MONKEY",
        "EMPTY",
        "LIGHT",
        "CAMERA",
    }
)
MIN_PRIMITIVE_SIZE: Final[float] = 0.0001
MAX_PRIMITIVE_SIZE: Final[float] = 10000.0
MIN_PRIMITIVE_SEGMENTS: Final[int] = 3
MAX_PRIMITIVE_SEGMENTS: Final[int] = 512

# ─── FR-Modeling-003: Topology ───────────────────────────────────────────────
ALLOWED_TOPOLOGY_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "extrude",
        "inset",
        "bevel",
        "subdivide",
        "bridge_loops",
    }
)
MAX_SELECTION_INDICES: Final[int] = 10000
MIN_TOPOLOGY_CUTS: Final[int] = 1
MAX_TOPOLOGY_CUTS: Final[int] = 64
MIN_BEVEL_OFFSET: Final[float] = 0.0
MAX_BEVEL_OFFSET: Final[float] = 100.0
MIN_TOPOLOGY_SEGMENTS: Final[int] = 1
MAX_TOPOLOGY_SEGMENTS: Final[int] = 32

# ─── FR-Modeling-004: Mesh Cleanup ───────────────────────────────────────────
ALLOWED_CLEANUP_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "merge_by_distance",
        "dissolve_degenerate",
        "fill_holes",
        "convert_tris_quads",
    }
)
MIN_MERGE_DISTANCE: Final[float] = 0.0
MAX_MERGE_DISTANCE: Final[float] = 10.0
MIN_CLEANUP_SIDES: Final[int] = 0
MAX_CLEANUP_SIDES: Final[int] = 64

# ─── FR-Modeling-005: Normals ────────────────────────────────────────────────
ALLOWED_NORMALS_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "recalculate_normals",
        "flip_normals",
        "set_shading",
    }
)
MIN_AUTO_SMOOTH_ANGLE: Final[float] = 0.0
MAX_AUTO_SMOOTH_ANGLE: Final[float] = 180.0

# ─── FR-Modeling-006: Mesh Transform ─────────────────────────────────────────
ALLOWED_MESH_TRANSFORM_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "transform_geometry",
        "set_origin",
        "symmetrize_mesh",
    }
)
ALLOWED_ORIGIN_TYPES: Final[frozenset[str]] = frozenset(
    {
        "GEOMETRY_ORIGIN",
        "ORIGIN_GEOMETRY",
        "ORIGIN_CURSOR",
        "ORIGIN_CENTER_OF_MASS",
    }
)
ALLOWED_SYMMETRIZE_AXES: Final[frozenset[str]] = frozenset(
    {
        "NEGATIVE_X",
        "POSITIVE_X",
        "NEGATIVE_Y",
        "POSITIVE_Y",
        "NEGATIVE_Z",
        "POSITIVE_Z",
    }
)

# ─── FR-Modeling-007: Object Transform ───────────────────────────────────────
ALLOWED_OBJECT_TRANSFORM_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "set_object_transform",
        "apply_transform",
    }
)

# ─── FR-Modeling-008: Modifier ───────────────────────────────────────────────
ALLOWED_MODIFIER_TYPES: Final[frozenset[str]] = frozenset(
    {
        "SUBSURF",
        "BEVEL",
        "BOOLEAN",
        "ARRAY",
        "MIRROR",
        "SOLIDIFY",
        "DECIMATE",
        "REMESH",
        "WEIGHTED_NORMAL",
    }
)
ALLOWED_MODIFIER_ACTIONS: Final[frozenset[str]] = frozenset(
    {
        "add",
        "configure",
        "apply",
        "remove",
    }
)
MIN_SUBSURF_LEVELS: Final[int] = 0
MAX_SUBSURF_LEVELS: Final[int] = 6
MIN_ARRAY_COUNT: Final[int] = 1
MAX_ARRAY_COUNT: Final[int] = 1000
MIN_SOLIDIFY_THICKNESS: Final[float] = -100.0
MAX_SOLIDIFY_THICKNESS: Final[float] = 100.0

# ─── FR-Modeling-009: UV Layout ──────────────────────────────────────────────
ALLOWED_UV_METHODS: Final[frozenset[str]] = frozenset(
    {
        "UNWRAP",
        "SMART_PROJECT",
        "PACK_ISLANDS",
        "CUBE_PROJECT",
    }
)
MAX_UV_LAYER_NAME_LENGTH: Final[int] = 128
MIN_UV_ANGLE_LIMIT: Final[float] = 1.0
MAX_UV_ANGLE_LIMIT: Final[float] = 89.0
MIN_UV_ISLAND_MARGIN: Final[float] = 0.0
MAX_UV_ISLAND_MARGIN: Final[float] = 1.0

# ─── FR-Modeling-010: Vertex Attribute ───────────────────────────────────────
MAX_ATTRIBUTE_NAME_LENGTH: Final[int] = 128
ALLOWED_ATTRIBUTE_DOMAINS: Final[frozenset[str]] = frozenset(
    {
        "POINT",
        "EDGE",
        "FACE",
        "CORNER",
    }
)
ALLOWED_ATTRIBUTE_DATA_TYPES: Final[frozenset[str]] = frozenset(
    {
        "FLOAT",
        "INT",
        "FLOAT_VECTOR",
        "FLOAT_COLOR",
        "BOOLEAN",
    }
)
MIN_VERTEX_WEIGHT: Final[float] = 0.0
MAX_VERTEX_WEIGHT: Final[float] = 1.0

# ─── Domain Event Names ──────────────────────────────────────────────────────
EVENT_MESH_INSPECTED: Final[str] = "modeling.mesh.inspected"
EVENT_PRIMITIVE_CREATED: Final[str] = "modeling.primitive.created"
EVENT_TOPOLOGY_UPDATED: Final[str] = "modeling.topology.updated"
EVENT_MESH_CLEANED: Final[str] = "modeling.mesh.cleaned"
EVENT_NORMALS_UPDATED: Final[str] = "modeling.normals.updated"
EVENT_MESH_TRANSFORM_UPDATED: Final[str] = "modeling.mesh_transform.updated"
EVENT_OBJECT_TRANSFORM_UPDATED: Final[str] = "modeling.object_transform.updated"
EVENT_MODIFIER_UPDATED: Final[str] = "modeling.modifier.updated"
EVENT_UV_UPDATED: Final[str] = "modeling.uv.updated"
EVENT_VERTEX_ATTRIBUTE_UPDATED: Final[str] = "modeling.vertex_attribute.updated"
