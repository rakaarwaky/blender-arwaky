"""Layout utility: stateless result parsers."""

from __future__ import annotations

import json
import logging
from typing import Any

from .taxonomy_layout_vo import (
    LayoutMutationVO,
    ObjectInfoVO,
    SceneCleanupVO,
    SceneInspectionVO,
)

logger = logging.getLogger(__name__)


def parse_json_payload(raw: object) -> dict[str, Any]:
    """Normalize executor outputs (ExecutionResult, dict, or JSON string) to a dict."""
    payload: object = raw
    if hasattr(raw, "output"):
        payload = raw.output
    elif hasattr(raw, "data"):
        payload = raw.data

    if isinstance(payload, dict) and isinstance(payload.get("output"), str):
        payload = payload["output"]

    if isinstance(payload, dict):
        return payload
    if isinstance(payload, str):
        stripped = payload.strip()
        if not stripped:
            return {}
        for candidate in (stripped, stripped.splitlines()[-1]):
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                continue
    return {}


def parse_scene_inspection(raw: object) -> SceneInspectionVO:
    """Parse raw gateway response into SceneInspectionVO."""
    data = parse_json_payload(raw)
    return SceneInspectionVO(
        scene_name=str(data.get("scene_name", "")),
        unit_scale=float(data.get("unit_scale", 1.0)),
        unit_system=str(data.get("unit_system", "METRIC")),
        total_object_count=int(data.get("total_object_count", len(data.get("objects", [])))),
        objects=tuple(data.get("objects", ())),
        collections=tuple(str(c) for c in data.get("collections", ())),
        active_camera=str(data["active_camera"]) if data.get("active_camera") else None,
        success=True,
        message="Scene inspected",
    )


def parse_object_info(raw: object, object_name: str) -> ObjectInfoVO:
    """Parse raw gateway response into ObjectInfoVO."""
    data = parse_json_payload(raw)
    loc = tuple(float(v) for v in data.get("location", (0.0, 0.0, 0.0))[:3])
    rot = tuple(float(v) for v in data.get("rotation", (0.0, 0.0, 0.0))[:3])
    scl = tuple(float(v) for v in data.get("scale", (1.0, 1.0, 1.0))[:3])
    dims = tuple(float(v) for v in data.get("dimensions", (0.0, 0.0, 0.0))[:3])
    matrix = tuple(tuple(float(v) for v in row) for row in data.get("world_matrix", ()))
    return ObjectInfoVO(
        name=str(data.get("name", object_name)),
        object_type=str(data.get("object_type", data.get("type", "MESH"))),
        location=(loc[0], loc[1], loc[2]) if len(loc) == 3 else (0.0, 0.0, 0.0),
        rotation=(rot[0], rot[1], rot[2]) if len(rot) == 3 else (0.0, 0.0, 0.0),
        scale=(scl[0], scl[1], scl[2]) if len(scl) == 3 else (1.0, 1.0, 1.0),
        dimensions=(dims[0], dims[1], dims[2]) if len(dims) == 3 else (0.0, 0.0, 0.0),
        world_matrix=matrix,
        parent=str(data["parent"]) if data.get("parent") else None,
        collections=tuple(str(c) for c in data.get("collections", ())),
        visible=bool(data.get("visible", True)),
        success=True,
        message="Object inspected",
    )


def parse_scene_cleanup(raw: object, scope: str, dry_run: bool) -> SceneCleanupVO:
    """Parse raw gateway response into SceneCleanupVO."""
    data = parse_json_payload(raw)
    return SceneCleanupVO(
        scope=str(data.get("scope", scope)),
        dry_run=bool(data.get("dry_run", dry_run)),
        removed_count=int(data.get("removed_count", 0)),
        candidate_names=tuple(str(c) for c in data.get("candidate_names", ())),
        preserved_names=tuple(str(p) for p in data.get("preserved_names", ())),
        success=True,
        message="Scene cleanup dry-run completed" if dry_run else "Scene cleanup completed",
    )


def parse_layout_mutation(raw: object, target_name: str, message: str) -> LayoutMutationVO:
    """Parse raw gateway response into LayoutMutationVO."""
    data = parse_json_payload(raw)
    raw_details = data.get("details")
    if isinstance(raw_details, dict):
        details = dict(raw_details)
    elif raw_details is not None:
        logger.warning("Expected dict for mutation details, got %s", type(raw_details).__name__)
        details = {"details_raw": raw_details}
    else:
        details = {}
    return LayoutMutationVO(
        changed=bool(data.get("changed", True)),
        target_name=str(data.get("target_name", target_name)),
        details=details,
        success=True,
        message=message,
    )
