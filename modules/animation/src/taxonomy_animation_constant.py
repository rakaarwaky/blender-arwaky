"""Animation taxonomy constants.

Stable domain constants and validation bounds for animation operations (FR-Animation-001..012).
"""

from __future__ import annotations

from typing import Final

# ─── Scene Sentinel & Default Frame Range ─────────────────────
#: Sentinel value for `AnimationMutationVO.object_name` marking a scene-level
#: (timeline) mutation rather than a named object.
SCENE_OBJECT_SENTINEL: Final[str] = "__scene__"
DEFAULT_BAKED_ACTION_NAME: Final[str] = "Baked_NLA_Assembly"
DEFAULT_FRAME_START: Final[int] = 1
DEFAULT_FRAME_END: Final[int] = 250
DEFAULT_FRAME_CURRENT: Final[int] = 1

# ─── Bounds & Limits ──────────────────────────────────────────
MIN_LIMIT: Final[int] = 1
MAX_LIMIT: Final[int] = 1000
DEFAULT_LIMIT: Final[int] = 100

MIN_FRAME: Final[int] = -100000
MAX_FRAME: Final[int] = 100000

MAX_NAME_LENGTH: Final[int] = 256
MAX_PATH_LENGTH: Final[int] = 4096
MAX_CATALOG_PATH_LENGTH: Final[int] = 1024

MIN_INDEX: Final[int] = 0
MAX_INDEX: Final[int] = 3
#: FR-Animation-002: rotation_quaternion and vector data paths accept index 0..255.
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

# Part B (FR-Animation-009..012): F-Curve editing constants.
MIN_FCURVE_FACTOR: Final[float] = 0.0
MAX_FCURVE_FACTOR: Final[float] = 1.0
MIN_FCURVE_ITERATIONS: Final[int] = 1
MAX_FCURVE_ITERATIONS: Final[int] = 100

# Part B (FR-Animation-009..012): Driver defaults.
DEFAULT_DRIVER_FACTOR: Final[float] = 1.0
MIN_DRIVER_FACTOR: Final[float] = 0.0
MAX_DRIVER_FACTOR: Final[float] = 10.0
DEFAULT_DRIVER_DATA_TYPE: Final[str] = "AUTO"
DEFAULT_DRIVER_EXPRESSION: Final[str] = ""
DEFAULT_DRIVER_TARGET_OBJECT: Final[str] = ""
DEFAULT_DRIVER_TARGET_BONE: Final[str] = ""
DEFAULT_DRIVER_TARGET_PROPERTY: Final[str] = ""
DEFAULT_DRIVER_TARGET_SUB_PROP: Final[str] = ""
DEFAULT_DRIVER_TARGET_INDEX: Final[int] = 0

# Part B (FR-Animation-010): Keying set defaults.
DEFAULT_KEYING_SET_NAME: Final[str] = "KeyingSet"
MIN_KEYING_SET_PATH: Final[int] = 0
MAX_KEYING_SET_PATH: Final[int] = 10000

# Part B (FR-Animation-011): Action layer defaults.
DEFAULT_ACTION_LAYER_NAME: Final[str] = "Layer.001"
DEFAULT_ACTION_SLOT_ID: Final[str] = "SLOT.001"

# Part B (FR-Animation-012): F-curve editing defaults.
DEFAULT_FCURVE_FACTOR: Final[float] = 0.5
DEFAULT_FCURVE_ITERATIONS: Final[int] = 1

VECTOR_KEYFRAME_PATHS: Final[frozenset[str]] = frozenset({"rotation_quaternion", "scale", "location", "visibility"})
NLA_STRIP_SETTABLE_FIELDS: Final[str] = (
    "frame_start, scale, repeat, blend_in, blend_out, influence, blend_type, extrapolation, reverse"
)
NLA_LAYER_SETTABLE_FIELDS: Final[str] = "blend_type, influence, is_solo, is_muted"

# ─── Allowlisted Data Paths & Formats ─────────────────────────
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

# Part B (FR-Animation-009..012): F-Curve editing enums.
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
