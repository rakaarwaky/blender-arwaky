"""Compositor capability executor for FR-Compositor-003 (Color)."""

from __future__ import annotations

from dataclasses import replace

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorColorProtocol,
    ICompositorEventEmitter,
)
from .taxonomy_compositor_constant import (
    ALLOWED_COLOR_MODES,
    ALLOWED_COLOR_NODE_TYPES,
    ALLOWED_COLOR_SPACES,
    ALLOWED_PREMUL_MODES,
    MAX_EXPOSURE,
    MAX_GAMMA,
    MIN_EXPOSURE,
    MIN_GAMMA,
)
from .taxonomy_compositor_event import COMPOSITOR_COLOR_CONFIGURED
from .taxonomy_compositor_vo import CompositorColorRequestVO, CompositorMutationVO
from .utility_compositor_code_builder import (
    build_color_code,
    validate_finite,
    validate_finite_tuple,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    emit_compositor_event,
    execute_compositor_code,
    parse_compositor_mutation_vo,
)


# ─── Block 1: Module Declaration ───
class CompositorColorExecutor(ICompositorColorProtocol):
    """Execute FR-Compositor-003 color grading and color space operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_COLOR_NODE_TYPES, "color")
        normalized = self._validate_and_normalize(request)
        code = build_color_code(normalized, create=True)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_COLOR_CONFIGURED,
            "color",
            mutation,
        )
        return mutation

    async def configure_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure a color node")
        normalized = self._validate_and_normalize(request)
        code = build_color_code(normalized, create=False)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_COLOR_CONFIGURED,
            "color",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_and_normalize(self, request: CompositorColorRequestVO) -> CompositorColorRequestVO:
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
        for field_name, vec in (("lift", request.lift), ("gamma_rgb", request.gamma_rgb), ("gain", request.gain)):
            if vec is not None:
                if len(vec) != 3:
                    raise ValueError(f"{field_name} must have 3 RGB elements, got {len(vec)}")
                validate_finite_tuple(vec, field_name)
        if request.from_interop_id is not None and request.from_interop_id not in ALLOWED_COLOR_SPACES:
            raise ValueError(f"Unknown color space: {request.from_interop_id}. Allowed: {sorted(ALLOWED_COLOR_SPACES)}")
        if request.to_interop_id is not None and request.to_interop_id not in ALLOWED_COLOR_SPACES:
            raise ValueError(f"Unknown color space: {request.to_interop_id}. Allowed: {sorted(ALLOWED_COLOR_SPACES)}")
        color_mode = request.color_mode
        if color_mode is not None:
            color_mode = str(color_mode).upper()
            if color_mode not in ALLOWED_COLOR_MODES:
                raise ValueError(
                    f"Unsupported color_mode: {request.color_mode}. Allowed: {sorted(ALLOWED_COLOR_MODES)}"
                )
        premul_mode = request.premul_mode
        if premul_mode is not None:
            premul_mode = str(premul_mode).upper()
            if premul_mode not in ALLOWED_PREMUL_MODES:
                raise ValueError(
                    f"Unsupported premul_mode: {request.premul_mode}. Allowed: {sorted(ALLOWED_PREMUL_MODES)}"
                )
        return replace(request, color_mode=color_mode, premul_mode=premul_mode)
