"""VSE proxy and cache capability executor (FR-Vse-006)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from .contract_vse_protocol import IVseProxyProtocol
from .taxonomy_vse_constant import ALLOWED_PROXY_SIZES, ALLOWED_TIMECODE_MODES
from .taxonomy_vse_vo import SequenceMutationVO, VseProxyRequestVO
from .utility_vse_code_builder import (
    build_configure_proxies_code,
    build_rebuild_proxies_code,
    build_refresh_sequencer_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_strip_name,
)


# ─── Block 1: Module Declaration ───
class VseProxyExecutor(IVseProxyProtocol):
    """Configure VSE strip proxies, rebuild proxies, and manage sequencer cache."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def configure_proxies(self, request: VseProxyRequestVO) -> SequenceMutationVO:
        name = validate_strip_name(request.strip_name or "")
        if not request.sizes or not set(request.sizes).issubset(ALLOWED_PROXY_SIZES):
            raise ValueError("sizes must be a non-empty subset of {25, 50, 75, 100}")
        if not 1 <= int(request.quality) <= 100:
            raise ValueError("quality must be between 1 and 100")
        timecode = str(request.timecode or "RECORD_RUN").upper()
        if timecode not in ALLOWED_TIMECODE_MODES:
            raise ValueError(f"Unsupported timecode mode: {timecode}")
        normalized = replace(request, timecode=timecode)
        result = await execute_gateway_code(self._code_executor, build_configure_proxies_code(normalized))
        return parse_mutation_result(result, default_strip_name=name, default_message="Proxies configured")

    async def rebuild_proxies(self, strip_name: str) -> SequenceMutationVO:
        name = validate_strip_name(strip_name)
        result = await execute_gateway_code(self._code_executor, build_rebuild_proxies_code(name))
        return parse_mutation_result(result, default_strip_name=name, default_message="Proxies rebuilt")

    async def refresh_sequencer(self, request: VseProxyRequestVO | None = None) -> SequenceMutationVO:
        if (
            request is not None
            and request.cache_memory_limit_mb is not None
            and not 64 <= int(request.cache_memory_limit_mb) <= 65536
        ):
            raise ValueError("cache_memory_limit_mb must be between 64 and 65536")
        result = await execute_gateway_code(self._code_executor, build_refresh_sequencer_code(request))
        return parse_mutation_result(result, default_message="Sequencer refreshed")


# ─── Block 3: Module Helpers ───
