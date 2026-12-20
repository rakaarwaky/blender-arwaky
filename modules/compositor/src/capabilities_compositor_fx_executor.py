"""Compositor capability executor for FR-Compositor-004 (FX)."""

from __future__ import annotations

import logging

from .contract_compositor_protocol import ICompositorFxProtocol
from .taxonomy_compositor_constant import (
    ALLOWED_BLUR_FILTER_TYPES,
    ALLOWED_FX_NODE_TYPES,
    ALLOWED_GLARE_QUALITIES,
    ALLOWED_GLARE_TYPES,
    MAX_BLUR_ITERATIONS,
    MAX_BLUR_SIZE,
)
from .taxonomy_compositor_event import COMPOSITOR_FX_CONFIGURED, CompositorDomainEvent
from .taxonomy_compositor_vo import CompositorFxRequestVO, CompositorMutationVO
from .utility_compositor_code_builder import (
    build_fx_code,
    validate_finite,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    parse_compositor_gateway_result,
    parse_compositor_mutation_vo,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CompositorFxExecutor(ICompositorFxProtocol):
    """Execute FR-Compositor-004 blur, glare, denoise, and filter operations."""

    def __init__(self, code_executor: object, event_emitter: object | None = None) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_FX_NODE_TYPES, "fx")
        self._validate_params(request)
        code = build_fx_code(request, create=True)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def configure_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure an FX node")
        self._validate_params(request)
        code = build_fx_code(request, create=False)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_params(self, request: CompositorFxRequestVO) -> None:
        for field_name, val in (("size_x", request.size_x), ("size_y", request.size_y)):
            if val is not None:
                num = validate_finite(val, field_name)
                if num < 0 or num > MAX_BLUR_SIZE:
                    raise ValueError(f"{field_name} must be between 0 and {MAX_BLUR_SIZE}")
        if request.iterations is not None and not 0 <= int(request.iterations) <= MAX_BLUR_ITERATIONS:
            raise ValueError(f"iterations must be between 0 and {MAX_BLUR_ITERATIONS}")
        if request.filter_type is not None and request.filter_type not in ALLOWED_BLUR_FILTER_TYPES:
            raise ValueError(f"Unsupported blur filter_type: {request.filter_type}")
        if request.glare_type is not None and request.glare_type not in ALLOWED_GLARE_TYPES:
            raise ValueError(f"Unsupported glare_type: {request.glare_type}")
        if request.quality is not None and request.quality not in ALLOWED_GLARE_QUALITIES:
            raise ValueError(f"Unsupported glare quality: {request.quality}")
        for field_name, val in (
            ("threshold", request.threshold),
            ("mix", request.mix),
            ("f_stop", request.f_stop),
            ("z_scale", request.z_scale),
        ):
            if val is not None:
                validate_finite(val, field_name)

    async def _execute(self, code: str):
        raw = await self._code_executor.execute_blender_code(code)  # type: ignore[attr-defined]
        return parse_compositor_gateway_result(raw)

    async def _emit(self, mutation: CompositorMutationVO) -> None:
        if self._event_emitter is None:
            return
        event = CompositorDomainEvent(
            event_name=COMPOSITOR_FX_CONFIGURED,
            subsystem="fx",
            changed=mutation.changed,
            node_name=mutation.node_name,
            message=mutation.message,
        )
        try:
            await self._event_emitter.emit(event)  # type: ignore[attr-defined]
        except Exception:
            logger.warning("Failed to emit %s", COMPOSITOR_FX_CONFIGURED)
