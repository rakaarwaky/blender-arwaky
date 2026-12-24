"""Compositor capability executor for FR-Compositor-004 (FX)."""

from __future__ import annotations

from dataclasses import replace

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorFxProtocol,
)
from .taxonomy_compositor_constant import (
    ALLOWED_BLUR_FILTER_TYPES,
    ALLOWED_FX_NODE_TYPES,
    ALLOWED_GLARE_QUALITIES,
    ALLOWED_GLARE_TYPES,
    MAX_BLUR_ITERATIONS,
    MAX_BLUR_SIZE,
)
from .taxonomy_compositor_event import COMPOSITOR_FX_CONFIGURED
from .taxonomy_compositor_vo import CompositorFxRequestVO, CompositorMutationVO
from .utility_compositor_code_builder import (
    build_fx_code,
    validate_finite,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    emit_compositor_event,
    execute_compositor_code,
    parse_compositor_mutation_vo,
)


# ─── Block 1: Module Declaration ───
class CompositorFxExecutor(ICompositorFxProtocol):
    """Execute FR-Compositor-004 blur, glare, denoise, and filter operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_FX_NODE_TYPES, "fx")
        normalized = self._validate_and_normalize(request)
        code = build_fx_code(normalized, create=True)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_FX_CONFIGURED,
            "fx",
            mutation,
        )
        return mutation

    async def configure_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure an FX node")
        normalized = self._validate_and_normalize(request)
        code = build_fx_code(normalized, create=False)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_FX_CONFIGURED,
            "fx",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_and_normalize(self, request: CompositorFxRequestVO) -> CompositorFxRequestVO:
        for field_name, val in (("size_x", request.size_x), ("size_y", request.size_y)):
            if val is not None:
                num = validate_finite(val, field_name)
                if num < 0 or num > MAX_BLUR_SIZE:
                    raise ValueError(f"{field_name} must be between 0 and {MAX_BLUR_SIZE}")
        if request.iterations is not None and not 0 <= int(request.iterations) <= MAX_BLUR_ITERATIONS:
            raise ValueError(f"iterations must be between 0 and {MAX_BLUR_ITERATIONS}")
        filter_type = request.filter_type
        if filter_type is not None:
            filter_type = str(filter_type).upper()
            if filter_type not in ALLOWED_BLUR_FILTER_TYPES:
                raise ValueError(
                    f"Unsupported blur filter_type: {request.filter_type}. Allowed: {sorted(ALLOWED_BLUR_FILTER_TYPES)}"
                )
        glare_type = request.glare_type
        if glare_type is not None:
            glare_type = str(glare_type).upper()
            if glare_type not in ALLOWED_GLARE_TYPES:
                raise ValueError(
                    f"Unsupported glare_type: {request.glare_type}. Allowed: {sorted(ALLOWED_GLARE_TYPES)}"
                )
        quality = request.quality
        if quality is not None:
            quality = str(quality).upper()
            if quality not in ALLOWED_GLARE_QUALITIES:
                raise ValueError(
                    f"Unsupported glare quality: {request.quality}. Allowed: {sorted(ALLOWED_GLARE_QUALITIES)}"
                )
        for field_name, val in (
            ("threshold", request.threshold),
            ("mix", request.mix),
            ("f_stop", request.f_stop),
            ("z_scale", request.z_scale),
        ):
            if val is not None:
                validate_finite(val, field_name)
        return replace(request, filter_type=filter_type, glare_type=glare_type, quality=quality)
