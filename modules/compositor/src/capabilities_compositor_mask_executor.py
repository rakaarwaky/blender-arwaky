"""Compositor capability executor for FR-Compositor-005 (Mask)."""

from __future__ import annotations

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorMaskProtocol,
)
from .taxonomy_compositor_constant import ALLOWED_MASK_NODE_TYPES, MAX_SPLINE_POINTS
from .taxonomy_compositor_event import COMPOSITOR_MASK_CONFIGURED
from .taxonomy_compositor_vo import CompositorMaskRequestVO, CompositorMutationVO
from .utility_compositor_code_builder import (
    build_mask_data_code,
    build_matte_code,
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
class CompositorMaskExecutor(ICompositorMaskProtocol):
    """Execute FR-Compositor-005 mask data block and matte/keying operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_mask_data(self, request: CompositorMaskRequestVO) -> CompositorMutationVO:
        if not request.points or len(request.points) > MAX_SPLINE_POINTS:
            raise ValueError(f"Mask spline points must contain between 1 and {MAX_SPLINE_POINTS} points")
        for idx, pt in enumerate(request.points):
            if len(pt) != 2:
                raise ValueError(f"Mask spline point [{idx}] must have 2 coordinates (x, y), got {len(pt)}")
            x, y = validate_finite_tuple(pt, f"points[{idx}]")
            if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
                raise ValueError(f"Mask spline point [{idx}] coordinates must be normalized in [0, 1]")
        code = build_mask_data_code(request)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_MASK_CONFIGURED,
            "mask",
            mutation,
        )
        return mutation

    async def create_matte_node(self, request: CompositorMaskRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_MASK_NODE_TYPES, "mask")
        self._validate_matte_params(request)
        code = build_matte_code(request, create=True)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_MASK_CONFIGURED,
            "mask",
            mutation,
        )
        return mutation

    async def configure_matte_node(self, request: CompositorMaskRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure a matte node")
        self._validate_matte_params(request)
        code = build_matte_code(request, create=False)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_MASK_CONFIGURED,
            "mask",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_matte_params(self, request: CompositorMaskRequestVO) -> None:
        if request.index is not None and int(request.index) < 0:
            raise ValueError("IDMask index must be non-negative")
        if request.threshold is not None:
            validate_finite(request.threshold, "threshold")
        if request.key_color is not None:
            if len(request.key_color) != 4:
                raise ValueError(f"key_color must have 4 RGBA elements, got {len(request.key_color)}")
            validate_finite_tuple(request.key_color, "key_color")
