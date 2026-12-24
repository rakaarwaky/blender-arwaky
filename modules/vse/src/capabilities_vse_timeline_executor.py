"""VSE timeline editing capability executor (FR-Vse-002)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from .contract_vse_protocol import IVseTimelineProtocol
from .taxonomy_vse_constant import (
    ALLOWED_META_OPERATIONS,
    ALLOWED_SPLIT_MODES,
    ALLOWED_TIMELINE_OPERATIONS,
)
from .taxonomy_vse_vo import SequenceMutationVO, VseTimelineRequestVO
from .utility_vse_code_builder import (
    build_meta_strip_code,
    build_timeline_edit_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_frame,
    validate_strip_name,
)


# ─── Block 1: Module Declaration ───
class VseTimelineExecutor(IVseTimelineProtocol):
    """Non-destructive timeline edits, cuts, slips, swaps, gaps, and meta-strips."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def edit_timeline(self, request: VseTimelineRequestVO) -> SequenceMutationVO:
        if request.operation not in ALLOWED_TIMELINE_OPERATIONS:
            raise ValueError(f"Unsupported timeline operation: {request.operation}")
        normalized = self._validate_and_normalize(request)
        result = await execute_gateway_code(self._code_executor, build_timeline_edit_code(normalized))
        return parse_mutation_result(
            result,
            default_strip_name=normalized.strip_names[0] if normalized.strip_names else None,
            default_message=f"Timeline operation {normalized.operation} completed",
        )

    async def manage_meta_strip(self, request: VseTimelineRequestVO) -> SequenceMutationVO:
        if request.operation not in ALLOWED_META_OPERATIONS:
            raise ValueError(f"Unsupported meta strip operation: {request.operation}")
        normalized = self._validate_and_normalize(request, is_meta=True)
        result = await execute_gateway_code(self._code_executor, build_meta_strip_code(normalized))
        return parse_mutation_result(
            result,
            default_strip_name=normalized.strip_names[0] if normalized.strip_names else None,
            default_message=f"Meta strip operation {normalized.operation} completed",
        )

    # ─── Block 3: Module Helpers ───
    @staticmethod
    def _validate_and_normalize(request: VseTimelineRequestVO, is_meta: bool = False) -> VseTimelineRequestVO:
        if request.operation != "set_range_to_strips" and not request.strip_names:
            raise ValueError("strip_names are required for timeline editing")
        for name in request.strip_names:
            validate_strip_name(name)
        if is_meta and request.operation == "meta_make" and len(request.strip_names) < 2:
            raise ValueError("meta_make requires at least two strips")
        if request.frame is not None:
            validate_frame(request.frame)
        if request.offset:
            validate_frame(request.offset)
        split_mode = request.split_mode.upper()
        if split_mode not in ALLOWED_SPLIT_MODES:
            raise ValueError("split_mode must be SOFT or HARD")
        if request.meta_name and len(request.meta_name) > 128:
            raise ValueError("meta_name must be 1-128 characters")
        return replace(request, split_mode=split_mode)
