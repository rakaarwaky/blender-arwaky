"""VSE retiming capability executor (FR-Vse-004)."""

from __future__ import annotations

import math
from typing import Any

from .contract_vse_protocol import IVseRetimingProtocol
from .taxonomy_vse_constant import ALLOWED_RETIMING_OPS
from .taxonomy_vse_vo import SequenceMutationVO, VseRetimingRequestVO
from .utility_vse_code_builder import (
    build_retiming_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_frame,
    validate_strip_name,
)


# ─── Block 1: Module Declaration ───
class VseRetimingExecutor(IVseRetimingProtocol):
    """Configure non-linear strip retiming keys, speed segments, and freeze frames."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def configure_retiming(self, request: VseRetimingRequestVO) -> SequenceMutationVO:
        name = validate_strip_name(request.strip_name)
        if request.operation not in ALLOWED_RETIMING_OPS:
            raise ValueError(f"Unsupported retiming operation: {request.operation}")
        speed = float(request.speed)
        if not math.isfinite(speed) or not 0.01 <= speed <= 100.0:
            raise ValueError("speed must be between 0.01 and 100.0")
        if not 1 <= int(request.duration) <= 10000:
            raise ValueError("duration must be between 1 and 10000 frames")
        if request.frame is not None:
            validate_frame(request.frame)
        result = await execute_gateway_code(self._code_executor, build_retiming_code(request))
        return parse_mutation_result(
            result,
            default_strip_name=name,
            default_message=f"Retiming {request.operation} completed",
        )


# ─── Block 3: Module Helpers ───
