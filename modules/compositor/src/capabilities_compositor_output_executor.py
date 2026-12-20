"""Compositor capability executor for FR-Compositor-002 (Output)."""

from __future__ import annotations

import logging

from .contract_compositor_protocol import ICompositorOutputProtocol
from .taxonomy_compositor_constant import ALLOWED_COLOR_MODES, ALLOWED_OUTPUT_FORMATS
from .taxonomy_compositor_event import COMPOSITOR_OUTPUT_CONFIGURED, CompositorDomainEvent
from .taxonomy_compositor_vo import CompositorMutationVO, CompositorOutputRequestVO
from .utility_compositor_code_builder import (
    build_frames_cache_code,
    build_output_file_code,
    build_viewer_code,
)
from .utility_compositor_result_parser import (
    parse_compositor_gateway_result,
    parse_compositor_mutation_vo,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CompositorOutputExecutor(ICompositorOutputProtocol):
    """Execute FR-Compositor-002 output file, viewer, and cache operations."""

    def __init__(self, code_executor: object, event_emitter: object | None = None) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_output_file(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        file_format = str(request.file_format).upper()
        if file_format not in ALLOWED_OUTPUT_FORMATS:
            raise ValueError(f"Unsupported compositor output format: {request.file_format}")
        color_mode = str(request.color_mode).upper()
        if color_mode not in ALLOWED_COLOR_MODES:
            raise ValueError(f"Unsupported compositor color mode: {request.color_mode}")
        code = build_output_file_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def configure_viewer(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        code = build_viewer_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def set_frames_cache(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        if request.use_compositor_frames_cache is None:
            raise ValueError("use_compositor_frames_cache must be specified")
        code = build_frames_cache_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw, default_changed=False)
        await self._emit(mutation)
        return mutation

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str):
        raw = await self._code_executor.execute_blender_code(code)  # type: ignore[attr-defined]
        return parse_compositor_gateway_result(raw)

    async def _emit(self, mutation: CompositorMutationVO) -> None:
        if self._event_emitter is None:
            return
        event = CompositorDomainEvent(
            event_name=COMPOSITOR_OUTPUT_CONFIGURED,
            subsystem="output",
            changed=mutation.changed,
            node_name=mutation.node_name,
            message=mutation.message,
        )
        try:
            await self._event_emitter.emit(event)  # type: ignore[attr-defined]
        except Exception:
            logger.warning("Failed to emit %s", COMPOSITOR_OUTPUT_CONFIGURED)
