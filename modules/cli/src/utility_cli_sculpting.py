"""Sculpting capability for the CLI action router.

Holds all control-flow for sculpting domain actions so the surface file
remains presentation-only (AES406).
"""

from __future__ import annotations

import asyncio
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, is_dataclass
from typing import Any

from modules.sculpting.src.taxonomy_sculpting_code_builder_support import SCULPT_ACTION_VO_TYPES
from modules.sculpting.src.taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokePointVO,
    SculptStrokeRequestVO,
)


def execute_sculpting_action(
    sculpting_service: Any,
    action_name: str,
    params: dict[str, object],
) -> dict[str, object]:
    """Route sculpting actions through the injected sculpting service."""
    object_name = str(params.get("object_name", ""))
    correlation_id = str(params.get("correlation_id") or "") or uuid.uuid4().hex

    def _as_float(val: object, default: float) -> float:
        return default if val is None else float(str(val))

    def _as_int(val: object, default: int) -> int:
        return default if val is None else int(str(val))

    if action_name in {"set_sculpt_mode", "symmetrize_sculpt", "set_pivot_position"}:
        request: object = SculptModeRequestVO(
            object_name=object_name,
            enabled=bool(params.get("enabled", True)),
            symmetry_x=bool(params.get("symmetry_x", False)),
            symmetry_y=bool(params.get("symmetry_y", False)),
            symmetry_z=bool(params.get("symmetry_z", False)),
            direction=str(params.get("direction", "POSITIVE_X")),
            pivot_mode=str(params.get("pivot_mode", "ORIGIN")),
            correlation_id=correlation_id,
        )
    elif action_name in {"apply_brush_stroke", "apply_mesh_filter", "apply_cloth_filter"}:
        raw_points = params.get("stroke_points") or []
        points: list[SculptStrokePointVO] = []
        if isinstance(raw_points, (list, tuple)):
            for item in raw_points:
                if isinstance(item, SculptStrokePointVO):
                    points.append(item)
                elif isinstance(item, dict):
                    loc = item.get("location", (0.0, 0.0, 0.0))
                    points.append(
                        SculptStrokePointVO(
                            location=(float(loc[0]), float(loc[1]), float(loc[2])),
                            pressure=_as_float(item.get("pressure"), 1.0),
                        )
                    )
        request = SculptStrokeRequestVO(
            object_name=object_name,
            brush_type=str(params.get("brush_type", "DRAW")),
            radius=_as_float(params.get("radius"), 50.0),
            strength=_as_float(params.get("strength"), 0.5),
            stroke_points=tuple(points),
            filter_type=str(params.get("filter_type", "GRAVITY" if action_name == "apply_cloth_filter" else "SMOOTH")),
            correlation_id=correlation_id,
        )
    elif action_name in {"configure_dyntopo", "flood_fill_dyntopo"}:
        request = DyntopoRequestVO(
            object_name=object_name,
            enabled=bool(params.get("enabled", True)),
            detail_size=_as_float(params.get("detail_size"), 12.0),
            refine_method=str(params.get("refine_method", "SUBDIVIDE_COLLAPSE")),
            type_method=str(params.get("type_method", "RELATIVE")),
            correlation_id=correlation_id,
        )
    elif action_name in {"configure_multires", "subdivide_multires", "voxel_remesh", "quad_remesh"}:
        request = SculptRemeshRequestVO(
            object_name=object_name,
            levels=_as_int(params.get("levels"), 1),
            sculpt_levels=_as_int(params.get("sculpt_levels"), 1),
            render_levels=_as_int(params.get("render_levels"), 1),
            voxel_size=_as_float(params.get("voxel_size"), 0.05),
            target_faces=_as_int(params.get("target_faces"), 5000),
            correlation_id=correlation_id,
        )
    elif action_name in {"init_mask", "filter_mask", "mask_from_cavity", "extract_masked_mesh"}:
        request = SculptMaskRequestVO(
            object_name=object_name,
            init_mode=str(params.get("init_mode", "RANDOM_PER_VERTEX")),
            filter_type=str(params.get("filter_type", "SMOOTH")),
            iterations=_as_int(params.get("iterations"), 1),
            threshold=_as_float(params.get("threshold"), 0.5),
            extracted_name=str(params.get("extracted_name", "")),
            correlation_id=correlation_id,
        )
    else:
        request = FaceSetRequestVO(
            object_name=object_name,
            init_mode=str(params.get("init_mode", "LOOSE_PARTS")),
            edit_mode=str(params.get("edit_mode", "GROW")),
            strength=_as_float(params.get("strength"), 0.5),
            extracted_name=str(params.get("extracted_name", "")),
            correlation_id=correlation_id,
        )

    # Keep the action → VO mapping consistent with the shared
    # SCULPT_ACTION_VO_TYPES table in the sculpting taxonomy module.
    expected_type = SCULPT_ACTION_VO_TYPES.get(action_name)
    if expected_type is not None and not isinstance(request, expected_type):
        raise ValueError(f"Action {action_name} expects {expected_type.__name__}")

    coro = getattr(sculpting_service, action_name)(request)
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        result = asyncio.run(coro)
    else:
        with ThreadPoolExecutor(max_workers=1) as pool:
            result = pool.submit(asyncio.run, coro).result()
    if is_dataclass(result) and not isinstance(result, type):
        return asdict(result)
    return result if isinstance(result, dict) else {"result": result}
