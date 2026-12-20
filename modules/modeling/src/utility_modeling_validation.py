"""Stateless validation helpers for modeling requests.

Utility layer: pure functions, depends only on taxonomy and stdlib.
"""

from __future__ import annotations

import math

from .taxonomy_modeling_constant import (
    ALLOWED_CLEANUP_OPERATIONS,
    ALLOWED_NORMALS_OPERATIONS,
    ALLOWED_PRIMITIVE_TYPES,
    ALLOWED_TOPOLOGY_OPERATIONS,
    MAX_AUTO_SMOOTH_ANGLE,
    MAX_BEVEL_OFFSET,
    MAX_CLEANUP_SIDES,
    MAX_INSPECTION_LIMIT,
    MAX_MERGE_DISTANCE,
    MAX_PRIMITIVE_SEGMENTS,
    MAX_PRIMITIVE_SIZE,
    MAX_SELECTION_INDICES,
    MAX_TOPOLOGY_CUTS,
    MAX_TOPOLOGY_SEGMENTS,
    MIN_AUTO_SMOOTH_ANGLE,
    MIN_BEVEL_OFFSET,
    MIN_CLEANUP_SIDES,
    MIN_INSPECTION_LIMIT,
    MIN_MERGE_DISTANCE,
    MIN_PRIMITIVE_SEGMENTS,
    MIN_PRIMITIVE_SIZE,
    MIN_TOPOLOGY_CUTS,
    MIN_TOPOLOGY_SEGMENTS,
)
from .taxonomy_modeling_vo import (
    MeshCleanupRequestVO,
    MeshNormalsRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
)


def validate_object_name(object_name: object) -> str:
    """Validate that an object name is a non-empty string."""
    if not isinstance(object_name, str):
        raise ValueError("object_name must be a string")
    name = object_name.strip()
    if not name:
        raise ValueError("object_name must not be empty")
    return name


def validate_inspection_limit(limit: int) -> int:
    """Validate mesh inspection limit is within 1..1000."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError(f"limit must be an integer, got {type(limit).__name__}")
    if not MIN_INSPECTION_LIMIT <= limit <= MAX_INSPECTION_LIMIT:
        raise ValueError(f"limit must be between {MIN_INSPECTION_LIMIT} and {MAX_INSPECTION_LIMIT}, got {limit}")
    return limit


def validate_finite_vector3(
    vector: tuple[float, float, float],
    label: str = "vector",
    allow_zero: bool = True,
) -> tuple[float, float, float]:
    """Validate a 3-element numeric vector contains only finite floats."""
    if len(vector) != 3:
        raise ValueError(f"{label} must have exactly 3 components")
    result: list[float] = []
    for index, value in enumerate(vector):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{label}[{index}] must be numeric")
        fval = float(value)
        if not math.isfinite(fval):
            raise ValueError(f"{label}[{index}] must be finite")
        result.append(fval)
    if not allow_zero and all(v == 0.0 for v in result):
        raise ValueError(f"{label} must not be a zero vector")
    return (result[0], result[1], result[2])


def validate_primitive_request(
    request: PrimitiveCreationRequestVO,
) -> tuple[str, float, int, tuple[float, float, float]]:
    """Validate FR-Modeling-002 primitive creation parameters."""
    primitive_type = str(request.primitive_type).strip().upper()
    if primitive_type not in ALLOWED_PRIMITIVE_TYPES:
        raise ValueError(f"Unsupported primitive_type: {request.primitive_type}")

    if isinstance(request.size, bool) or not isinstance(request.size, (int, float)):
        raise ValueError("size must be numeric")
    size = float(request.size)
    if not math.isfinite(size) or not MIN_PRIMITIVE_SIZE <= size <= MAX_PRIMITIVE_SIZE:
        raise ValueError(f"size must be between {MIN_PRIMITIVE_SIZE} and {MAX_PRIMITIVE_SIZE}, got {request.size}")

    if isinstance(request.segments, bool) or not isinstance(request.segments, int):
        raise ValueError("segments must be an integer")
    segments = request.segments
    if not MIN_PRIMITIVE_SEGMENTS <= segments <= MAX_PRIMITIVE_SEGMENTS:
        raise ValueError(
            f"segments must be between {MIN_PRIMITIVE_SEGMENTS} and {MAX_PRIMITIVE_SEGMENTS}, got {segments}"
        )

    location = validate_finite_vector3(request.location, label="location", allow_zero=True)
    return primitive_type, size, segments, location


def validate_topology_request(
    request: TopologyEditRequestVO,
) -> tuple[str, str, tuple[int, ...], float, int, int]:
    """Validate FR-Modeling-003 topology edit parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_TOPOLOGY_OPERATIONS:
        raise ValueError(f"Unsupported topology operation: {request.operation}")

    if len(request.selection_indices) > MAX_SELECTION_INDICES:
        raise ValueError(f"selection_indices must not exceed {MAX_SELECTION_INDICES} entries")
    indices: list[int] = []
    for idx in request.selection_indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError(f"selection index must be a non-negative integer, got {idx!r}")
        indices.append(idx)

    if isinstance(request.offset, bool) or not isinstance(request.offset, (int, float)):
        raise ValueError("offset must be numeric")
    offset = float(request.offset)
    if not math.isfinite(offset) or not MIN_BEVEL_OFFSET <= offset <= MAX_BEVEL_OFFSET:
        raise ValueError(f"offset must be between {MIN_BEVEL_OFFSET} and {MAX_BEVEL_OFFSET}, got {request.offset}")

    if isinstance(request.cuts, bool) or not isinstance(request.cuts, int):
        raise ValueError("cuts must be an integer")
    if not MIN_TOPOLOGY_CUTS <= request.cuts <= MAX_TOPOLOGY_CUTS:
        raise ValueError(f"cuts must be between {MIN_TOPOLOGY_CUTS} and {MAX_TOPOLOGY_CUTS}, got {request.cuts}")

    if isinstance(request.segments, bool) or not isinstance(request.segments, int):
        raise ValueError("segments must be an integer")
    if not MIN_TOPOLOGY_SEGMENTS <= request.segments <= MAX_TOPOLOGY_SEGMENTS:
        raise ValueError(
            f"segments must be between {MIN_TOPOLOGY_SEGMENTS} and {MAX_TOPOLOGY_SEGMENTS}, got {request.segments}"
        )

    return object_name, operation, tuple(indices), offset, request.cuts, request.segments


def validate_cleanup_request(request: MeshCleanupRequestVO) -> tuple[str, str, float, int]:
    """Validate FR-Modeling-004 mesh cleanup parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_CLEANUP_OPERATIONS:
        raise ValueError(f"Unsupported cleanup operation: {request.operation}")

    if isinstance(request.merge_distance, bool) or not isinstance(request.merge_distance, (int, float)):
        raise ValueError("merge_distance must be numeric")
    merge_distance = float(request.merge_distance)
    if not math.isfinite(merge_distance) or not MIN_MERGE_DISTANCE <= merge_distance <= MAX_MERGE_DISTANCE:
        raise ValueError(
            f"merge_distance must be between {MIN_MERGE_DISTANCE} and {MAX_MERGE_DISTANCE}, got {request.merge_distance}"
        )

    if isinstance(request.sides, bool) or not isinstance(request.sides, int):
        raise ValueError("sides must be an integer")
    if not MIN_CLEANUP_SIDES <= request.sides <= MAX_CLEANUP_SIDES:
        raise ValueError(f"sides must be between {MIN_CLEANUP_SIDES} and {MAX_CLEANUP_SIDES}, got {request.sides}")

    return object_name, operation, merge_distance, request.sides


def validate_normals_request(request: MeshNormalsRequestVO) -> tuple[str, str, float | None]:
    """Validate FR-Modeling-005 normals parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_NORMALS_OPERATIONS:
        raise ValueError(f"Unsupported normals operation: {request.operation}")

    angle: float | None = None
    if request.angle_degrees is not None:
        if isinstance(request.angle_degrees, bool) or not isinstance(request.angle_degrees, (int, float)):
            raise ValueError("angle_degrees must be numeric")
        angle = float(request.angle_degrees)
        if not math.isfinite(angle) or not MIN_AUTO_SMOOTH_ANGLE <= angle <= MAX_AUTO_SMOOTH_ANGLE:
            raise ValueError(
                f"angle_degrees must be between {MIN_AUTO_SMOOTH_ANGLE} and {MAX_AUTO_SMOOTH_ANGLE}, got {angle}"
            )

    return object_name, operation, angle
