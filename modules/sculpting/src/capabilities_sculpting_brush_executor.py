"""Capability: Sculpt brush stroke and filter executor (FR-Sculpting-002)."""

from __future__ import annotations

import logging
import math
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_sculpting_protocol import ISculptingBrushProtocol
from .taxonomy_sculpting_constant import (
    MAX_BRUSH_RADIUS,
    MAX_BRUSH_STRENGTH,
    MAX_FILTER_STRENGTH,
    MAX_STROKE_POINTS,
    MAX_STROKE_PRESSURE,
    MIN_BRUSH_RADIUS,
    MIN_BRUSH_STRENGTH,
    MIN_FILTER_STRENGTH,
    MIN_STROKE_PRESSURE,
    VALID_BRUSH_TYPES,
    VALID_CLOTH_FILTER_TYPES,
    VALID_MESH_FILTER_TYPES,
)
from .taxonomy_sculpting_event import SculptingStrokeAppliedEvent
from .taxonomy_sculpting_vo import SculptingMutationVO, SculptStrokeRequestVO
from .utility_sculpting_code_builder import (
    build_brush_stroke_code,
    build_cloth_filter_code,
    build_mesh_filter_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result

logger = logging.getLogger("BlenderMCPServer")


class SculptingBrushExecutor(ISculptingBrushProtocol):
    """Capability for FR-Sculpting-002: brush strokes and mesh/cloth filters."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Any = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def apply_brush_stroke(self, request: SculptStrokeRequestVO) -> SculptingMutationVO:
        """Apply a bounded sculpt brush stroke."""
        await self._validate_object_name(request.object_name)
        if request.brush_type not in VALID_BRUSH_TYPES:
            raise ValueError(f"Unsupported brush type: {request.brush_type}")
        radius = float(request.radius)
        if not math.isfinite(radius) or not (MIN_BRUSH_RADIUS <= radius <= MAX_BRUSH_RADIUS):
            raise ValueError(f"radius must be between {MIN_BRUSH_RADIUS} and {MAX_BRUSH_RADIUS}")
        strength = float(request.strength)
        if not math.isfinite(strength) or not (MIN_BRUSH_STRENGTH <= strength <= MAX_BRUSH_STRENGTH):
            raise ValueError(f"strength must be between {MIN_BRUSH_STRENGTH} and {MAX_BRUSH_STRENGTH}")
        if not request.stroke_points or len(request.stroke_points) > MAX_STROKE_POINTS:
            raise ValueError(f"stroke_points must contain between 1 and {MAX_STROKE_POINTS} points")
        for pt in request.stroke_points:
            if len(pt.location) != 3 or not all(math.isfinite(float(c)) for c in pt.location):
                raise ValueError("Each stroke point location must contain 3 finite coordinates")
            pressure = float(pt.pressure)
            if not math.isfinite(pressure) or not (MIN_STROKE_PRESSURE <= pressure <= MAX_STROKE_PRESSURE):
                raise ValueError(f"stroke point pressure must be between {MIN_STROKE_PRESSURE} and {MAX_STROKE_PRESSURE}")

        return await self._run(
            build_brush_stroke_code(request),
            object_name=request.object_name,
            operation="apply_brush_stroke",
            correlation_id=request.correlation_id,
        )

    async def apply_mesh_filter(self, request: SculptStrokeRequestVO) -> SculptingMutationVO:
        """Apply a bounded global sculpt mesh filter."""
        await self._validate_object_name(request.object_name)
        if request.filter_type not in VALID_MESH_FILTER_TYPES:
            raise ValueError(f"Unsupported mesh filter type: {request.filter_type}")
        await self._validate_filter_strength(request.strength)
        return await self._run(
            build_mesh_filter_code(request),
            object_name=request.object_name,
            operation="apply_mesh_filter",
            correlation_id=request.correlation_id,
        )

    async def apply_cloth_filter(self, request: SculptStrokeRequestVO) -> SculptingMutationVO:
        """Apply a bounded sculpt cloth filter."""
        await self._validate_object_name(request.object_name)
        if request.filter_type not in VALID_CLOTH_FILTER_TYPES:
            raise ValueError(f"Unsupported cloth filter type: {request.filter_type}")
        await self._validate_filter_strength(request.strength)
        return await self._run(
            build_cloth_filter_code(request),
            object_name=request.object_name,
            operation="apply_cloth_filter",
            correlation_id=request.correlation_id,
        )

    # ─── Block 3: Module Helpers ───
    async def _validate_object_name(self, object_name: str) -> None:
        if not str(object_name).strip():
            raise ValueError("object_name must not be empty")

    async def _validate_filter_strength(self, value: float) -> None:
        strength = float(value)
        if not math.isfinite(strength) or not (MIN_FILTER_STRENGTH <= strength <= MAX_FILTER_STRENGTH):
            raise ValueError(f"strength must be between {MIN_FILTER_STRENGTH} and {MAX_FILTER_STRENGTH}")

    async def _run(
        self,
        code: PythonCode,
        *,
        object_name: str,
        operation: str,
        correlation_id: str,
    ) -> SculptingMutationVO:
        raw = await self._execute_code(code)
        mutation = parse_sculpting_mutation_result(
            raw,
            default_object_name=object_name,
            default_operation=operation,
            event_name="sculpting.stroke.applied",
        )
        event = SculptingStrokeAppliedEvent(
            object_name=mutation.object_name,
            operation=mutation.operation,
            changed=mutation.changed,
            correlation_id=correlation_id,
        )
        if self._event_emitter is not None:
            try:
                await self._event_emitter.emit(event)
            except Exception:
                logger.warning("Failed to emit SculptingStrokeAppliedEvent")
        return mutation

    async def _execute_code(self, code: PythonCode) -> object:
        try:
            if hasattr(self._code_executor, "execute_blender_code"):
                return await self._code_executor.execute_blender_code(code)
            return await self._code_executor.execute_python(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Sculpting brush gateway failure: {exc}") from exc

    def __repr__(self) -> str:
        return "SculptingBrushExecutor()"
