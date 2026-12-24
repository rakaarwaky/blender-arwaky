"""Rigging domain constants and safety bounds."""

from __future__ import annotations

from typing import Final

MAX_ARMATURE_INSPECT_LIMIT: Final[int] = 1000
MAX_BONE_CHILDREN: Final[int] = 64
MAX_BONE_NAME_LENGTH: Final[int] = 128
MAX_COLLECTION_NAME_LENGTH: Final[int] = 128
MAX_CONSTRAINT_NAME_LENGTH: Final[int] = 128
MAX_SUBTARGET_LENGTH: Final[int] = 128
MAX_SHAPE_KEY_NAME_LENGTH: Final[int] = 128
MAX_ARMATURE_MODIFIERS: Final[int] = 64
MAX_POSE_BONES_INSPECT: Final[int] = 1000
MAX_CONSTRAINTS_PER_BONE: Final[int] = 32
MAX_TOTAL_CONSTRAINTS: Final[int] = 128
MAX_SHAPE_KEYS_INSPECT: Final[int] = 128
MAX_POSE_LOCATION: Final[float] = 100000.0
MAX_POSE_SCALE: Final[float] = 1000.0
MAX_SHAPE_KEY_SLIDER: Final[float] = 10.0
MAX_IK_CHAIN_COUNT: Final[int] = 128
MAX_SUBDIVIDE_CUTS: Final[int] = 64

ALLOWED_CONSTRAINT_TYPES: Final[frozenset[str]] = frozenset(
    {
        "COPY_LOCATION",
        "COPY_ROTATION",
        "COPY_SCALE",
        "LIMIT_LOCATION",
        "LIMIT_ROTATION",
        "LIMIT_SCALE",
        "TRACK_TO",
        "DAMPED_TRACK",
        "LOCKED_TRACK",
        "IK",
        "SPLINE_IK",
        "STRETCH_TO",
        "CHILD_OF",
        "FOLLOW_PATH",
        "ARMATURE",
        "ACTION",
    }
)

ALLOWED_ROTATION_MODES: Final[frozenset[str]] = frozenset(
    {
        "QUATERNION",
        "XYZ",
        "XZY",
        "YXZ",
        "YZX",
        "ZXY",
        "ZYX",
        "AXIS_ANGLE",
    }
)

ALLOWED_EDIT_BONE_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "add",
        "rename",
        "parent",
        "extrude",
        "subdivide",
        "symmetrize",
        "remove",
    }
)

ALLOWED_BONE_COLLECTION_OPERATIONS: Final[frozenset[str]] = frozenset(
    {
        "create",
        "rename",
        "remove",
        "visibility",
    }
)

ALLOWED_BONE_COLOR_PALETTES: Final[frozenset[str]] = frozenset(
    {
        "DEFAULT",
        "CUSTOM",
        *(f"THEME{i:02d}" for i in range(1, 21)),
    }
)
