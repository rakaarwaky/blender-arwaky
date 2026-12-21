"""VSE text and subtitle capability executor (FR-Vse-005)."""

from __future__ import annotations

import math
from dataclasses import replace
from typing import Any

from .contract_vse_protocol import IVseTextProtocol
from .taxonomy_vse_constant import ALLOWED_ALIGN_X, ALLOWED_ALIGN_Y
from .taxonomy_vse_vo import SequenceMutationVO, VseTextRequestVO
from .utility_vse_code_builder import (
    build_configure_text_strip_code,
    build_create_text_strip_code,
    build_export_subtitles_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_channel,
    validate_frame,
    validate_output_file_path,
    validate_rgba,
    validate_strip_name,
)


# ─── Block 1: Module Declaration ───
class VseTextExecutor(IVseTextProtocol):
    """Create and configure text overlay strips and export subtitles."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_text_strip(self, request: VseTextRequestVO) -> SequenceMutationVO:
        name = validate_strip_name(request.strip_name)
        normalized = self._validate_and_normalize(request, require_bounds=True)
        result = await execute_gateway_code(self._code_executor, build_create_text_strip_code(normalized))
        return parse_mutation_result(
            result,
            default_strip_name=name,
            default_strip_type="TEXT",
            default_message="Text strip created",
        )

    async def configure_text_strip(self, request: VseTextRequestVO) -> SequenceMutationVO:
        name = validate_strip_name(request.strip_name)
        normalized = self._validate_and_normalize(request, require_bounds=False)
        result = await execute_gateway_code(self._code_executor, build_configure_text_strip_code(normalized))
        return parse_mutation_result(
            result,
            default_strip_name=name,
            default_strip_type="TEXT",
            default_message="Text strip configured",
        )

    async def export_subtitles(self, output_path: str) -> SequenceMutationVO:
        validated = validate_output_file_path(output_path, allowed_suffixes=(".srt", ".vtt"))
        result = await execute_gateway_code(self._code_executor, build_export_subtitles_code(validated))
        return parse_mutation_result(result, default_message="Subtitles exported")

    # ─── Block 3: Module Helpers ───
    @staticmethod
    def _validate_and_normalize(request: VseTextRequestVO, *, require_bounds: bool) -> VseTextRequestVO:
        if request.text is not None and len(request.text) > 4096:
            raise ValueError("text content must be <= 4096 characters")
        if request.font_size is not None and not 4 <= int(request.font_size) <= 1000:
            raise ValueError("font_size must be between 4 and 1000")
        validate_rgba(request.color, "color")
        validate_rgba(request.shadow_color, "shadow_color")
        validate_rgba(request.box_color, "box_color")
        if request.location is not None and (
            len(request.location) != 2 or not all(math.isfinite(float(v)) for v in request.location)
        ):
            raise ValueError("location must be two finite floats")
        if request.wrap_width is not None:
            wrap = float(request.wrap_width)
            if not math.isfinite(wrap) or wrap < 0.0:
                raise ValueError("wrap_width must be a finite number >= 0")
        align_x = request.align_x.upper() if request.align_x is not None else None
        if align_x is not None and align_x not in ALLOWED_ALIGN_X:
            raise ValueError("align_x must be LEFT, CENTER, or RIGHT")
        align_y = request.align_y.upper() if request.align_y is not None else None
        if align_y is not None and align_y not in ALLOWED_ALIGN_Y:
            raise ValueError("align_y must be TOP, CENTER, or BOTTOM")
        if require_bounds:
            validate_channel(request.channel)
            start = validate_frame(request.frame_start)
            end = validate_frame(request.frame_end)
            if end <= start:
                raise ValueError("frame_end must be greater than frame_start")
        return replace(request, align_x=align_x, align_y=align_y)
