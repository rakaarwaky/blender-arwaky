"""Capability: Dynamic Topology (Dyntopo) executor (FR-Sculpting-003)."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Callable, Coroutine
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
from .utility_sculpting_dyntopo_builder import (
    build_configure_dyntopo_code,
    build_flood_fill_dyntopo_code,
)
from .utility_sculpting_executor_support import emit_event_safely, execute_gateway_code
from .utility_sculpting_result_parser import parse_sculpting_mutation_result


class SculptingDyntopoExecutor(ISculptingDyntopoProtocol):
    """Capability for FR-Sculpting-003: Dynamic Topology configuration and flood fill."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Callable[[object], Coroutine[object, object, object]] | None = None,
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
            raise ValueError(f"detail_size must be between {MIN_DYNTOPO_DETAIL_SIZE} and {MAX_DYNTOPO_DETAIL_SIZE}")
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
        correlation_id: str | None = request.correlation_id
        raw = await execute_gateway_code(self._code_executor, str(code), operation=operation)
        mutation = parse_sculpting_mutation_result(
            raw,
            default_object_name=request.object_name,
            default_operation=operation,
        )
        event = DyntopoUpdatedEvent(
            object_name=mutation.object_name,
            enabled=mutation.dyntopo_enabled,
            detail_size=float(request.detail_size),
            correlation_id=correlation_id or "",
        )
        await emit_event_safely(self._event_emitter, event, operation)
        return dataclasses.replace(mutation, correlation_id=correlation_id)

    def __repr__(self) -> str:
        return "SculptingDyntopoExecutor()"
