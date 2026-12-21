"""Capability: Multiresolution and remesh executor (FR-Sculpting-004)."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Callable, Coroutine
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_sculpting_protocol import ISculptingRemeshProtocol
from .taxonomy_sculpting_constant import (
    MAX_MULTIRES_LEVELS,
    MAX_QUAD_TARGET_FACES,
    MAX_VOXEL_SIZE,
    MIN_MULTIRES_LEVELS,
    MIN_QUAD_TARGET_FACES,
    MIN_VOXEL_SIZE,
)
from .taxonomy_sculpting_event import SculptRemeshCompletedEvent
from .taxonomy_sculpting_vo import SculptingMutationVO, SculptRemeshRequestVO
from .utility_sculpting_executor_support import emit_event_safely, execute_gateway_code
from .utility_sculpting_remesh_builder import (
    build_configure_multires_code,
    build_quad_remesh_code,
    build_subdivide_multires_code,
    build_voxel_remesh_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result


class SculptingRemeshExecutor(ISculptingRemeshProtocol):
    """Capability for FR-Sculpting-004: Multiresolution and voxel/quad remesh."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Callable[[object], Coroutine[object, object, object]] | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_multires(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """Configure MultiresModifier preview/sculpt/render levels."""
        await self._validate_object_name(request.object_name)
        await self._validate_levels(request.levels, "levels")
        await self._validate_levels(request.sculpt_levels, "sculpt_levels")
        await self._validate_levels(request.render_levels, "render_levels")
        return await self._run(
            build_configure_multires_code(request),
            object_name=request.object_name,
            operation="configure_multires",
            correlation_id=request.correlation_id,
        )

    async def subdivide_multires(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """Subdivide MultiresModifier by bounded levels."""
        await self._validate_object_name(request.object_name)
        await self._validate_levels(request.levels, "levels")
        return await self._run(
            build_subdivide_multires_code(request),
            object_name=request.object_name,
            operation="subdivide_multires",
            correlation_id=request.correlation_id,
        )

    async def voxel_remesh(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """Execute bounded voxel_remesh on the mesh object."""
        await self._validate_object_name(request.object_name)
        voxel_size = float(request.voxel_size)
        if not math.isfinite(voxel_size) or not (MIN_VOXEL_SIZE <= voxel_size <= MAX_VOXEL_SIZE):
            raise ValueError(f"voxel_size must be between {MIN_VOXEL_SIZE} and {MAX_VOXEL_SIZE}")
        return await self._run(
            build_voxel_remesh_code(request),
            object_name=request.object_name,
            operation="voxel_remesh",
            correlation_id=request.correlation_id,
        )

    async def quad_remesh(self, request: SculptRemeshRequestVO) -> SculptingMutationVO:
        """Execute bounded quadriflow_remesh on the mesh object."""
        await self._validate_object_name(request.object_name)
        target_faces = int(request.target_faces)
        if not (MIN_QUAD_TARGET_FACES <= target_faces <= MAX_QUAD_TARGET_FACES):
            raise ValueError(f"target_faces must be between {MIN_QUAD_TARGET_FACES} and {MAX_QUAD_TARGET_FACES}")
        return await self._run(
            build_quad_remesh_code(request),
            object_name=request.object_name,
            operation="quad_remesh",
            correlation_id=request.correlation_id,
        )

    # ─── Block 3: Module Helpers ───
    async def _validate_object_name(self, object_name: str) -> None:
        if not str(object_name).strip():
            raise ValueError("object_name must not be empty")

    async def _validate_levels(self, value: int, field_name: str) -> None:
        levels = int(value)
        if not (MIN_MULTIRES_LEVELS <= levels <= MAX_MULTIRES_LEVELS):
            raise ValueError(f"{field_name} must be between {MIN_MULTIRES_LEVELS} and {MAX_MULTIRES_LEVELS}")

    async def _run(
        self,
        code: PythonCode,
        *,
        object_name: str,
        operation: str,
        correlation_id: str | None,
    ) -> SculptingMutationVO:
        raw = await execute_gateway_code(self._code_executor, str(code), operation=operation)
        mutation = parse_sculpting_mutation_result(
            raw,
            default_object_name=object_name,
            default_operation=operation,
        )
        event = SculptRemeshCompletedEvent(
            object_name=mutation.object_name,
            operation=mutation.operation,
            vertex_count=mutation.vertex_count,
            face_count=mutation.face_count,
            correlation_id=correlation_id or "",
        )
        await emit_event_safely(self._event_emitter, event, operation)
        return dataclasses.replace(mutation, correlation_id=correlation_id)

    def __repr__(self) -> str:
        return "SculptingRemeshExecutor()"
