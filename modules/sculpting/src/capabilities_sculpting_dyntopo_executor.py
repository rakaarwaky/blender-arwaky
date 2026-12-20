"""Capability: Dynamic Topology (Dyntopo) executor (FR-Sculpting-003)."""

from __future__ import annotations

import logging
import math
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_sculpting_protocol import ISculptingDyntopoProtocol
from .taxonomy_sculpting_constant import (
    MAX_DYNTOPO_DETAIL_SIZE,
    MIN_DYNTOPO_DETAIL_SIZE,
    VALID_DYNTOPO_REFINE_METHODS,
    VALID_DYNTOPO_TYPE_METHODS,
)
from .taxonomy_sculpting_event import DyntopoUpdatedEvent
from .taxonomy_sculpting_vo import DyntopoRequestVO, SculptingMutationVO
from .utility_sculpting_code_builder import (
    build_configure_dyntopo_code,
    build_flood_fill_dyntopo_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result

logger = logging.getLogger("BlenderMCPServer")


class SculptingDyntopoExecutor(ISculptingDyntopoProtocol):
    """Capability for FR-Sculpting-003: Dynamic Topology configuration and flood fill."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Any = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_dyntopo(self, request: DyntopoRequestVO) -> SculptingMutationVO:
        """Configure Dyntopo state, detail size, refine method, and type method."""
        await self._validate_request(request)
        return await self._run(
            build_configure_dyntopo_code(request),
            request=request,
            operation="configure_dyntopo",
        )

    async def flood_fill_dyntopo(self, request: DyntopoRequestVO) -> SculptingMutationVO:
        """Execute Dyntopo detail_flood_fill with validated detail_size."""
        await self._validate_request(request)
        return await self._run(
            build_flood_fill_dyntopo_code(request),
            request=request,
            operation="flood_fill_dyntopo",
        )

    # ─── Block 3: Module Helpers ───
    async def _validate_request(self, request: DyntopoRequestVO) -> None:
        if not str(request.object_name).strip():
            raise ValueError("object_name must not be empty")
        detail_size = float(request.detail_size)
        if not math.isfinite(detail_size) or not (MIN_DYNTOPO_DETAIL_SIZE <= detail_size <= MAX_DYNTOPO_DETAIL_SIZE):
            raise ValueError(
                f"detail_size must be between {MIN_DYNTOPO_DETAIL_SIZE} and {MAX_DYNTOPO_DETAIL_SIZE}"
            )
        if request.refine_method not in VALID_DYNTOPO_REFINE_METHODS:
            raise ValueError(f"Invalid refine_method: {request.refine_method}")
        if request.type_method not in VALID_DYNTOPO_TYPE_METHODS:
            raise ValueError(f"Invalid type_method: {request.type_method}")

    async def _run(
        self,
        code: PythonCode,
        *,
        request: DyntopoRequestVO,
        operation: str,
    ) -> SculptingMutationVO:
        raw = await self._execute_code(code)
        mutation = parse_sculpting_mutation_result(
            raw,
            default_object_name=request.object_name,
            default_operation=operation,
            event_name="sculpting.dyntopo.updated",
        )
        event = DyntopoUpdatedEvent(
            object_name=mutation.object_name,
            enabled=mutation.dyntopo_enabled,
            detail_size=float(request.detail_size),
            correlation_id=request.correlation_id,
        )
        if self._event_emitter is not None:
            try:
                await self._event_emitter.emit(event)
            except Exception:
                logger.warning("Failed to emit DyntopoUpdatedEvent")
        return mutation

    async def _execute_code(self, code: PythonCode) -> object:
        try:
            if hasattr(self._code_executor, "execute_blender_code"):
                return await self._code_executor.execute_blender_code(code)
            return await self._code_executor.execute_python(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Sculpting dyntopo gateway failure: {exc}") from exc

    def __repr__(self) -> str:
        return "SculptingDyntopoExecutor()"
