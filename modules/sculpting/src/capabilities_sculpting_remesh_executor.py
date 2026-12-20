"""Capability: Multiresolution and remesh executor (FR-Sculpting-004)."""

from __future__ import annotations

import logging
import math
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
from .utility_sculpting_code_builder import (
    build_configure_multires_code,
    build_quad_remesh_code,
    build_subdivide_multires_code,
    build_voxel_remesh_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result

logger = logging.getLogger("BlenderMCPServer")


class SculptingRemeshExecutor(ISculptingRemeshProtocol):
    """Capability for FR-Sculpting-004: Multiresolution and voxel/quad remesh."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Any = None,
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
        correlation_id: str,
    ) -> SculptingMutationVO:
        raw = await self._execute_code(code)
        mutation = parse_sculpting_mutation_result(
            raw,
            default_object_name=object_name,
            default_operation=operation,
            event_name="sculpting.remesh.completed",
        )
        event = SculptRemeshCompletedEvent(
            object_name=mutation.object_name,
            operation=mutation.operation,
            vertex_count=mutation.vertex_count,
            face_count=mutation.face_count,
            correlation_id=correlation_id,
        )
        if self._event_emitter is not None:
            try:
                await self._event_emitter.emit(event)
            except Exception:
                logger.warning("Failed to emit SculptRemeshCompletedEvent")
        return mutation

    async def _execute_code(self, code: PythonCode) -> object:
        try:
            if hasattr(self._code_executor, "execute_blender_code"):
                return await self._code_executor.execute_blender_code(code)
            return await self._code_executor.execute_python(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Sculpting remesh gateway failure: {exc}") from exc

    def __repr__(self) -> str:
        return "SculptingRemeshExecutor()"
