"""Capability: Sculpt face sets executor (FR-Sculpting-006)."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Callable, Coroutine
from typing import Any

from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_sculpting_protocol import ISculptingFaceSetProtocol
from .taxonomy_sculpting_constant import (
    MAX_FACE_SET_STRENGTH,
    MIN_FACE_SET_STRENGTH,
    VALID_FACE_SET_EDIT_MODES,
    VALID_FACE_SET_INIT_MODES,
)
from .taxonomy_sculpting_event import FaceSetUpdatedEvent
from .taxonomy_sculpting_vo import FaceSetRequestVO, SculptingMutationVO
from .utility_sculpting_executor_support import emit_event_safely, execute_gateway_code
from .utility_sculpting_face_set_builder import (
    build_create_face_set_code,
    build_edit_face_set_code,
    build_extract_face_set_code,
    build_init_face_sets_code,
)
from .utility_sculpting_result_parser import parse_sculpting_mutation_result


class SculptingFaceSetExecutor(ISculptingFaceSetProtocol):
    """Capability for FR-Sculpting-006: sculpt face set operations."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        event_emitter: Callable[[object], Coroutine[object, object, object]] | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def init_face_sets(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """Initialize face sets from validated mesh attribute mode."""
        await self._validate_object_name(request.object_name)
        if request.init_mode not in VALID_FACE_SET_INIT_MODES:
            raise ValueError(f"Unsupported face set init_mode: {request.init_mode}")
        return await self._run(
            build_init_face_sets_code(request),
            object_name=request.object_name,
            operation="init_face_sets",
            correlation_id=request.correlation_id,
        )

    async def create_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """Create a face set from the active mask."""
        await self._validate_object_name(request.object_name)
        return await self._run(
            build_create_face_set_code(request),
            object_name=request.object_name,
            operation="create_face_set",
            correlation_id=request.correlation_id,
        )

    async def edit_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """Edit face sets with validated edit_mode and bounded strength."""
        await self._validate_object_name(request.object_name)
        if request.edit_mode not in VALID_FACE_SET_EDIT_MODES:
            raise ValueError(f"Unsupported face set edit_mode: {request.edit_mode}")
        strength = float(request.strength)
        if not math.isfinite(strength) or not (MIN_FACE_SET_STRENGTH <= strength <= MAX_FACE_SET_STRENGTH):
            raise ValueError(f"strength must be between {MIN_FACE_SET_STRENGTH} and {MAX_FACE_SET_STRENGTH}")
        return await self._run(
            build_edit_face_set_code(request),
            object_name=request.object_name,
            operation="edit_face_set",
            correlation_id=request.correlation_id,
        )

    async def extract_face_set(self, request: FaceSetRequestVO) -> SculptingMutationVO:
        """Extract the active face set into a new mesh object."""
        await self._validate_object_name(request.object_name)
        return await self._run(
            build_extract_face_set_code(request),
            object_name=request.object_name,
            operation="extract_face_set",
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
        correlation_id: str | None,
    ) -> SculptingMutationVO:
        raw = await execute_gateway_code(self._code_executor, str(code), operation=operation)
        mutation = parse_sculpting_mutation_result(
            raw,
            default_object_name=object_name,
            default_operation=operation,
        )
        event = FaceSetUpdatedEvent(
            object_name=mutation.object_name,
            operation=mutation.operation,
            extracted_object_name=mutation.extracted_object_name,
            correlation_id=correlation_id or "",
        )
        await emit_event_safely(self._event_emitter, event, operation)
        return dataclasses.replace(mutation, correlation_id=correlation_id)

    def __repr__(self) -> str:
        return "SculptingFaceSetExecutor()"
