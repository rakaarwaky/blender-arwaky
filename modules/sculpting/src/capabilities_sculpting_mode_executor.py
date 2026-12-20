"""Capability: Sculpt mode, symmetry, and pivot executor (FR-Sculpting-001)."""

from __future__ import annotations

import logging
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_sculpting_protocol import ISculptingModeProtocol
from .taxonomy_sculpting_constant import VALID_PIVOT_MODES, VALID_SYMMETRY_DIRECTIONS
from .taxonomy_sculpting_event import SculptingModeUpdatedEvent
from .taxonomy_sculpting_vo import SculptingMutationVO, SculptModeRequestVO, SymmetryAxes
from .utility_sculpting_code_builder import (
    build_set_pivot_position_code,
    build_set_sculpt_mode_code,
    build_symmetrize_sculpt_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result

logger = logging.getLogger("BlenderMCPServer")


class SculptingModeExecutor(ISculptingModeProtocol):
    """Capability for FR-Sculpting-001: sculpt mode, symmetry, and pivot."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Any = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def set_sculpt_mode(self, request: SculptModeRequestVO) -> SculptingMutationVO:
        """Toggle sculpt mode and update symmetry axes."""
        await self._validate_object_name(request.object_name)
        return await self._run(
            build_set_sculpt_mode_code(request),
            object_name=request.object_name,
            operation="set_sculpt_mode",
            correlation_id=request.correlation_id,
        )

    async def symmetrize_sculpt(self, request: SculptModeRequestVO) -> SculptingMutationVO:
        """Symmetrize sculpt mesh along the validated direction."""
        await self._validate_object_name(request.object_name)
        if request.direction not in VALID_SYMMETRY_DIRECTIONS:
            raise ValueError(f"Invalid symmetry direction: {request.direction}")
        return await self._run(
            build_symmetrize_sculpt_code(request),
            object_name=request.object_name,
            operation="symmetrize_sculpt",
            correlation_id=request.correlation_id,
        )

    async def set_pivot_position(self, request: SculptModeRequestVO) -> SculptingMutationVO:
        """Set sculpt pivot position to the validated mode."""
        await self._validate_object_name(request.object_name)
        if request.pivot_mode not in VALID_PIVOT_MODES:
            raise ValueError(f"Invalid pivot mode: {request.pivot_mode}")
        return await self._run(
            build_set_pivot_position_code(request),
            object_name=request.object_name,
            operation="set_pivot_position",
            correlation_id=request.correlation_id,
        )

    # ─── Block 3: Module Helpers ───
    async def _validate_object_name(self, object_name: str) -> None:
        if not str(object_name).strip():
            raise ValueError("object_name must not be empty")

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
            event_name="sculpting.mode.updated",
        )
        event = SculptingModeUpdatedEvent(
            object_name=mutation.object_name,
            operation=mutation.operation,
            sculpt_mode_active=mutation.sculpt_mode_active,
            symmetry_axes=SymmetryAxes(mutation.symmetry_axes),
            correlation_id=correlation_id,
        )
        if self._event_emitter is not None:
            try:
                await self._event_emitter.emit(event)
            except Exception:
                logger.warning("Failed to emit SculptingModeUpdatedEvent")
        return mutation

    async def _execute_code(self, code: PythonCode) -> object:
        try:
            if hasattr(self._code_executor, "execute_blender_code"):
                return await self._code_executor.execute_blender_code(code)
            return await self._code_executor.execute_python(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Sculpting mode gateway failure: {exc}") from exc

    def __repr__(self) -> str:
        return "SculptingModeExecutor()"
