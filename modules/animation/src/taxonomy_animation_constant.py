"""Animation taxonomy constants.

Stable domain constants and validation bounds for animation operations (FR-Animation-001..012).
"""

from __future__ import annotations

from typing import Final

# ─── Bounds & Limits ──────────────────────────────────────────
MIN_LIMIT: Final[int] = 1
MAX_LIMIT: Final[int] = 1000
DEFAULT_LIMIT: Final[int] = 100

MIN_FRAME: Final[int] = -100000
MAX_FRAME: Final[int] = 100000

MAX_NAME_LENGTH: Final[int] = 256
MAX_SHORT_NAME_LENGTH: Final[int] = 128
MAX_PATH_LENGTH: Final[int] = 4096
MAX_CATALOG_PATH_LENGTH: Final[int] = 1024
MAX_LIST_ITEMS: Final[int] = 256
MAX_LAYER_INDEX: Final[int] = 64

MIN_INDEX: Final[int] = 0
MAX_INDEX: Final[int] = 3
MAX_VECTOR_INDEX: Final[int] = 255

MIN_SHAPE_KEY_VALUE: Final[float] = 0.0
MAX_SHAPE_KEY_VALUE: Final[float] = 1.0

MIN_BLEND_FACTOR: Final[float] = 0.0
MAX_BLEND_FACTOR: Final[float] = 1.0

MIN_NLA_SCALE: Final[float] = 0.001
MAX_NLA_SCALE: Final[float] = 1000.0
MIN_NLA_REPEAT: Final[float] = 0.001
MAX_NLA_REPEAT: Final[float] = 1000.0
MIN_NLA_BLEND: Final[float] = 0.0
MAX_NLA_BLEND: Final[float] = 100000.0
MIN_NLA_INFLUENCE: Final[float] = 0.0
MAX_NLA_INFLUENCE: Final[float] = 1.0
MIN_NLA_STEP: Final[int] = 1
MAX_NLA_STEP: Final[int] = 100

MIN_FCURVE_FACTOR: Final[float] = 0.0
MAX_FCURVE_FACTOR: Final[float] = 1.0
MIN_FCURVE_ITERATIONS: Final[int] = 1
MAX_FCURVE_ITERATIONS: Final[int] = 100

# ─── Allowlisted Data Paths & Formats ─────────────────────────
ALLOWED_KEYFRAME_PATHS: Final[frozenset[str]] = frozenset(
    {
        "location",
        "rotation_euler",
        "rotation_quaternion",
        "scale",
        "visibility",
        "value",
    }
)
ALLOWED_OBJECT_KEYFRAME_PATHS: Final[frozenset[str]] = frozenset(
    {
        "location",
        "rotation_euler",
        "scale",
    }
)
ALLOWED_POSE_BONE_PATHS: Final[frozenset[str]] = frozenset(
    {
        "location",
        "rotation_euler",
        "rotation_quaternion",
        "scale",
    }
)
ALLOWED_IMPORTERS: Final[frozenset[str]] = frozenset({"fbx", "bvh"})

# ─── NLA Enums & Rigify Controls ──────────────────────────────
ALLOWED_NLA_BLEND_TYPES: Final[frozenset[str]] = frozenset({"REPLACE", "ADD", "SUBTRACT", "MULTIPLY"})
ALLOWED_NLA_EXTRAPOLATIONS: Final[frozenset[str]] = frozenset({"NOTHING", "HOLD", "HOLD_FORWARD"})
FORBIDDEN_MASK_BONE_PREFIXES: Final[tuple[str, ...]] = ("DEF-", "MCH-", "ORG-")

# ─── F-Curve Enums (FR-Animation-012) ─────────────────────────
ALLOWED_FCURVE_EASINGS: Final[frozenset[str]] = frozenset(
    {
        "SINE",
        "CUBIC",
        "CUBIC_EASE_IN",
        "CUBIC_EASE_OUT",
        "CUBIC_EASE_IN_OUT",
        "LINEAR",
        "BOUNCE",
        "ELASTIC",
        "WAVE",
        "QUAD",
        "QUART",
        "QUINT",
        "CIRC",
    }
)
ALLOWED_FCURVE_INTERPOLATIONS: Final[frozenset[str]] = frozenset(
    {
        "CONSTANT",
        "LINEAR",
        "BEZIER",
        "SINE",
        "QUAD",
        "CUBIC",
        "QUART",
        "QUINT",
        "EXPO",
        "CIRC",
        "BACK",
        "BOUNCE",
        "ELASTIC",
    }
)
ALLOWED_FCURVE_HANDLES: Final[frozenset[str]] = frozenset({"FREE", "VECTOR", "ALIGNED", "AUTO", "AUTO_CLAMPED"})
ALLOWED_FCURVE_EXTRAPOLATIONS: Final[frozenset[str]] = frozenset({"CONSTANT", "LINEAR"})
