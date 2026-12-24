"""Compositor capability executor for FR-Compositor-002 (Output)."""

from __future__ import annotations

from dataclasses import replace

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorOutputProtocol,
)
from .taxonomy_compositor_constant import ALLOWED_COLOR_MODES, ALLOWED_OUTPUT_FORMATS
from .taxonomy_compositor_event import COMPOSITOR_OUTPUT_CONFIGURED
from .taxonomy_compositor_vo import CompositorMutationVO, CompositorOutputRequestVO
from .utility_compositor_code_builder import (
    build_frames_cache_code,
    build_output_file_code,
    build_viewer_code,
)
from .utility_compositor_result_parser import (
    emit_compositor_event,
    execute_compositor_code,
    parse_compositor_mutation_vo,
)


# ─── Block 1: Module Declaration ───
class CompositorOutputExecutor(ICompositorOutputProtocol):
    """Execute FR-Compositor-002 output file, viewer, and cache operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_output_file(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        normalized = self._validate_and_normalize(request)
        code = build_output_file_code(normalized)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_OUTPUT_CONFIGURED,
            "output",
            mutation,
        )
        return mutation

    async def configure_viewer(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        code = build_viewer_code(request)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_OUTPUT_CONFIGURED,
            "output",
            mutation,
        )
        return mutation

    async def set_frames_cache(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        if request.use_compositor_frames_cache is None:
            raise ValueError("use_compositor_frames_cache must be specified")
        code = build_frames_cache_code(request)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw, default_changed=False)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_OUTPUT_CONFIGURED,
            "output",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_and_normalize(self, request: CompositorOutputRequestVO) -> CompositorOutputRequestVO:
        file_format = str(request.file_format).upper()
        if file_format not in ALLOWED_OUTPUT_FORMATS:
            raise ValueError(
                f"Unsupported compositor output format: {request.file_format}. Allowed: {sorted(ALLOWED_OUTPUT_FORMATS)}"
            )
        color_mode = str(request.color_mode).upper()
        if color_mode not in ALLOWED_COLOR_MODES:
            raise ValueError(
                f"Unsupported compositor color mode: {request.color_mode}. Allowed: {sorted(ALLOWED_COLOR_MODES)}"
            )
        return replace(request, file_format=file_format, color_mode=color_mode)
