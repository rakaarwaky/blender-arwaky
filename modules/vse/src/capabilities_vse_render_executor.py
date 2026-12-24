"""VSE render capability executor (FR-Vse-007)."""

from __future__ import annotations

from typing import Any

from .contract_vse_protocol import IVseRenderProtocol
from .taxonomy_vse_vo import SequenceMutationVO
from .utility_vse_code_builder import (
    build_match_render_size_code,
    build_render_sequence_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_frame,
    validate_output_file_path,
    validate_strip_name,
)


# ─── Block 1: Module Declaration ───
class VseRenderExecutor(IVseRenderProtocol):
    """Render active VSE timeline while preserving original scene render settings."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def render(
        self,
        output_path: str,
        frame_start: int | None = None,
        frame_end: int | None = None,
    ) -> SequenceMutationVO:
        validated_path = validate_output_file_path(output_path)
        start = None if frame_start is None else validate_frame(frame_start)
        end = None if frame_end is None else validate_frame(frame_end)
        if start is not None and end is not None and end < start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        result = await execute_gateway_code(
            self._code_executor,
            build_render_sequence_code(validated_path, start, end),
        )
        return parse_mutation_result(result, default_message="Sequence render completed")

    async def match_render_size(self, strip_name: str | None = None) -> SequenceMutationVO:
        validated_strip = validate_strip_name(strip_name) if strip_name is not None else None
        result = await execute_gateway_code(
            self._code_executor,
            build_match_render_size_code(validated_strip),
        )
        return parse_mutation_result(
            result,
            default_strip_name=validated_strip,
            default_message="Render size matched to strip",
        )


# ─── Block 3: Module Helpers ───
