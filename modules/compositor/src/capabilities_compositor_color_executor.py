"""Compositor capability executor for FR-Compositor-003 (Color)."""

from __future__ import annotations

import logging

from .contract_compositor_protocol import ICompositorColorProtocol
from .taxonomy_compositor_constant import (
    ALLOWED_COLOR_MODES,
    ALLOWED_COLOR_NODE_TYPES,
    ALLOWED_COLOR_SPACES,
    MAX_EXPOSURE,
    MAX_GAMMA,
    MIN_EXPOSURE,
    MIN_GAMMA,
)
from .taxonomy_compositor_event import COMPOSITOR_COLOR_CONFIGURED, CompositorDomainEvent
from .taxonomy_compositor_vo import CompositorColorRequestVO, CompositorMutationVO
from .utility_compositor_code_builder import (
    build_color_code,
    validate_finite,
    validate_finite_tuple,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    parse_compositor_gateway_result,
    parse_compositor_mutation_vo,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CompositorColorExecutor(ICompositorColorProtocol):
    """Execute FR-Compositor-003 color grading and color space operations."""

    def __init__(self, code_executor: object, event_emitter: object | None = None) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_COLOR_NODE_TYPES, "color")
        self._validate_params(request)
        code = build_color_code(request, create=True)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def configure_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure a color node")
        self._validate_params(request)
        code = build_color_code(request, create=False)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_params(self, request: CompositorColorRequestVO) -> None:
        if request.exposure is not None:
            exp = validate_finite(request.exposure, "exposure")
            if not MIN_EXPOSURE <= exp <= MAX_EXPOSURE:
                raise ValueError(f"exposure must be between {MIN_EXPOSURE} and {MAX_EXPOSURE}")
        if request.gamma is not None:
            gam = validate_finite(request.gamma, "gamma")
            if not MIN_GAMMA <= gam <= MAX_GAMMA:
                raise ValueError(f"gamma must be between {MIN_GAMMA} and {MAX_GAMMA}")
        if request.bright is not None:
            validate_finite(request.bright, "bright")
        if request.contrast is not None:
            validate_finite(request.contrast, "contrast")
        if request.factor is not None:
            validate_finite(request.factor, "factor")
        if request.lift is not None:
            validate_finite_tuple(request.lift, "lift")
        if request.gamma_rgb is not None:
            validate_finite_tuple(request.gamma_rgb, "gamma_rgb")
        if request.gain is not None:
            validate_finite_tuple(request.gain, "gain")
        if request.from_interop_id is not None and request.from_interop_id not in ALLOWED_COLOR_SPACES:
            raise ValueError(f"Unknown color space: {request.from_interop_id}")
        if request.to_interop_id is not None and request.to_interop_id not in ALLOWED_COLOR_SPACES:
            raise ValueError(f"Unknown color space: {request.to_interop_id}")
        if request.color_mode is not None and request.color_mode not in ALLOWED_COLOR_MODES:
            raise ValueError(f"Unsupported color_mode: {request.color_mode}")

    async def _execute(self, code: str):
        raw = await self._code_executor.execute_blender_code(code)  # type: ignore[attr-defined]
        return parse_compositor_gateway_result(raw)

    async def _emit(self, mutation: CompositorMutationVO) -> None:
        if self._event_emitter is None:
            return
        event = CompositorDomainEvent(
            event_name=COMPOSITOR_COLOR_CONFIGURED,
            subsystem="color",
            changed=mutation.changed,
            node_name=mutation.node_name,
            message=mutation.message,
        )
        try:
            await self._event_emitter.emit(event)  # type: ignore[attr-defined]
        except Exception:
            logger.warning("Failed to emit %s", COMPOSITOR_COLOR_CONFIGURED)
