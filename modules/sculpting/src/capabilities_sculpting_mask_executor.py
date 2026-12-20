"""Capability: Sculpt mask executor (FR-Sculpting-005)."""

from __future__ import annotations

import logging
import math
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_sculpting_protocol import ISculptingMaskProtocol
from .taxonomy_sculpting_constant import (
    MAX_MASK_ITERATIONS,
    MAX_MASK_THRESHOLD,
    MIN_MASK_ITERATIONS,
    MIN_MASK_THRESHOLD,
    VALID_MASK_FILTER_TYPES,
    VALID_MASK_INIT_MODES,
)
from .taxonomy_sculpting_event import SculptMaskUpdatedEvent
from .taxonomy_sculpting_vo import SculptingMutationVO, SculptMaskRequestVO
from .utility_sculpting_code_builder import (
    build_extract_masked_mesh_code,
    build_filter_mask_code,
    build_init_mask_code,
    build_mask_from_cavity_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result

logger = logging.getLogger("BlenderMCPServer")


class SculptingMaskExecutor(ISculptingMaskProtocol):
    """Capability for FR-Sculpting-005: sculpt mask operations."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Any = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def init_mask(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """Initialize sculpt mask with validated mode."""
        await self._validate_object_name(request.object_name)
        if request.init_mode not in VALID_MASK_INIT_MODES:
            raise ValueError(f"Unsupported mask init_mode: {request.init_mode}")
        return await self._run(
            build_init_mask_code(request),
            object_name=request.object_name,
            operation="init_mask",
            correlation_id=request.correlation_id,
        )

    async def filter_mask(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """Filter sculpt mask with bounded iterations."""
        await self._validate_object_name(request.object_name)
        if request.filter_type not in VALID_MASK_FILTER_TYPES:
            raise ValueError(f"Unsupported mask filter_type: {request.filter_type}")
        iterations = int(request.iterations)
        if not (MIN_MASK_ITERATIONS <= iterations <= MAX_MASK_ITERATIONS):
            raise ValueError(f"iterations must be between {MIN_MASK_ITERATIONS} and {MAX_MASK_ITERATIONS}")
        return await self._run(
            build_filter_mask_code(request),
            object_name=request.object_name,
            operation="filter_mask",
            correlation_id=request.correlation_id,
        )

    async def mask_from_cavity(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """Generate sculpt mask from mesh cavity with bounded threshold."""
        await self._validate_object_name(request.object_name)
        threshold = float(request.threshold)
        if not math.isfinite(threshold) or not (MIN_MASK_THRESHOLD <= threshold <= MAX_MASK_THRESHOLD):
            raise ValueError(f"threshold must be between {MIN_MASK_THRESHOLD} and {MAX_MASK_THRESHOLD}")
        return await self._run(
            build_mask_from_cavity_code(request),
            object_name=request.object_name,
            operation="mask_from_cavity",
            correlation_id=request.correlation_id,
        )

    async def extract_masked_mesh(self, request: SculptMaskRequestVO) -> SculptingMutationVO:
        """Extract masked geometry into a new mesh object."""
        await self._validate_object_name(request.object_name)
        return await self._run(
            build_extract_masked_mesh_code(request),
            object_name=request.object_name,
            operation="extract_masked_mesh",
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
            event_name="sculpting.mask.updated",
        )
        event = SculptMaskUpdatedEvent(
            object_name=mutation.object_name,
            operation=mutation.operation,
            extracted_object_name=mutation.extracted_object_name,
            correlation_id=correlation_id,
        )
        if self._event_emitter is not None:
            try:
                await self._event_emitter.emit(event)
            except Exception:
                logger.warning("Failed to emit SculptMaskUpdatedEvent")
        return mutation

    async def _execute_code(self, code: PythonCode) -> object:
        try:
            if hasattr(self._code_executor, "execute_blender_code"):
                return await self._code_executor.execute_blender_code(code)
            return await self._code_executor.execute_python(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Sculpting mask gateway failure: {exc}") from exc

    def __repr__(self) -> str:
        return "SculptingMaskExecutor()"
