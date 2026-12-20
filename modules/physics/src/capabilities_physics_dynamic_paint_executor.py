"""Dynamic paint canvas & brush capability executor (FR-Physics-008)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsDynamicPaintProtocol
from modules.physics.src.taxonomy_physics_constant import (
    ALLOWED_DYNAMIC_PAINT_FORMATS,
    ALLOWED_DYNAMIC_PAINT_SURFACE_TYPES,
    MAX_FRAME,
    MIN_FRAME,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsDynamicPaintRequestVO,
    PhysicsMutationVO,
)
from modules.physics.src.utility_physics_sim_cache_builder import (
    build_dynamic_paint_bake_code,
    build_dynamic_paint_brush_code,
    build_dynamic_paint_canvas_code,
)


class PhysicsDynamicPaintExecutor(IPhysicsDynamicPaintProtocol):
    """Execute dynamic paint canvas, brush & bake operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def configure_dynamic_paint_canvas(
        self,
        object_name: str,
        enabled: bool,
        surface_type: str = "PAINT",
        surface_format: str = "VERTEX",
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO:
        normalized_surface = str(surface_type).upper()
        if normalized_surface not in ALLOWED_DYNAMIC_PAINT_SURFACE_TYPES:
            raise ValueError(f"Unsupported dynamic paint surface type: {normalized_surface}")
        normalized_format = str(surface_format).upper()
        if normalized_format not in ALLOWED_DYNAMIC_PAINT_FORMATS:
            raise ValueError(f"Unsupported dynamic paint format: {normalized_format}")
        f_start = int(frame_start)
        f_end = int(frame_end)
        if not MIN_FRAME <= f_start <= MAX_FRAME or not MIN_FRAME <= f_end <= MAX_FRAME:
            raise ValueError(f"frame must be between {MIN_FRAME} and {MAX_FRAME}")
        if f_end < f_start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        request = PhysicsDynamicPaintRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            role="CANVAS",
            surface_type=normalized_surface,
            surface_format=normalized_format,
            frame_start=f_start,
            frame_end=f_end,
        )
        result = await self._execute(build_dynamic_paint_canvas_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_dynamic_paint_canvas")),
            message=str(result.get("message", "")),
        )

    async def configure_dynamic_paint_brush(
        self,
        object_name: str,
        enabled: bool,
        paint_alpha: float = 1.0,
        paint_distance: float = 0.5,
    ) -> PhysicsMutationVO:
        alpha = float(paint_alpha)
        if not 0.0 <= alpha <= 1.0:
            raise ValueError("paint_alpha must be between 0.0 and 1.0")
        distance = float(paint_distance)
        if distance < 0.0:
            raise ValueError("paint_distance must be non-negative")
        request = PhysicsDynamicPaintRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            role="BRUSH",
            paint_alpha=alpha,
            paint_distance=distance,
        )
        result = await self._execute(build_dynamic_paint_brush_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_dynamic_paint_brush")),
            message=str(result.get("message", "")),
        )

    async def bake_dynamic_paint(
        self,
        object_name: str,
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO:
        f_start = int(frame_start)
        f_end = int(frame_end)
        if not MIN_FRAME <= f_start <= MAX_FRAME or not MIN_FRAME <= f_end <= MAX_FRAME:
            raise ValueError(f"frame must be between {MIN_FRAME} and {MAX_FRAME}")
        if f_end < f_start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        request = PhysicsDynamicPaintRequestVO(
            object_name=str(object_name),
            frame_start=f_start,
            frame_end=f_end,
        )
        result = await self._execute(build_dynamic_paint_bake_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "bake_dynamic_paint")),
            frame_start=f_start,
            frame_end=f_end,
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result
