"""Compositor capability executor for FR-Compositor-008 (Routing)."""

from __future__ import annotations

import math
from dataclasses import replace

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorRoutingProtocol,
)
from .taxonomy_compositor_constant import ALLOWED_ROUTING_NODE_TYPES, ALLOWED_SPLIT_AXES
from .taxonomy_compositor_event import COMPOSITOR_ROUTING_CONFIGURED
from .taxonomy_compositor_vo import CompositorMutationVO, CompositorRoutingRequestVO
from .utility_compositor_code_builder import (
    build_routing_code,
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
class CompositorRoutingExecutor(ICompositorRoutingProtocol):
    """Execute FR-Compositor-008 flow-control, view-switch, and tracking routing operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_ROUTING_NODE_TYPES, "routing")
        normalized = self._validate_and_normalize(request)
        code = build_routing_code(normalized, create=True)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_ROUTING_CONFIGURED,
            "routing",
            mutation,
        )
        return mutation

    async def configure_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure a routing node")
        normalized = self._validate_and_normalize(request)
        code = build_routing_code(normalized, create=False)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_ROUTING_CONFIGURED,
            "routing",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_and_normalize(self, request: CompositorRoutingRequestVO) -> CompositorRoutingRequestVO:
        axis = request.axis
        if axis is not None:
            axis = str(axis).upper()
            if axis not in ALLOWED_SPLIT_AXES:
                raise ValueError(f"Unsupported split axis: {request.axis}. Allowed: {sorted(ALLOWED_SPLIT_AXES)}")
        if request.factor is not None:
            fac = validate_finite(request.factor, "factor")
            if not 0.0 <= fac <= 1.0:
                raise ValueError("CompositorNodeSplit factor must be in [0, 1]")
        normalized_normal = request.normal
        if request.normal is not None:
            if len(request.normal) != 3:
                raise ValueError(f"normal must have 3 elements (x, y, z), got {len(request.normal)}")
            vec = validate_finite_tuple(request.normal, "normal")
            mag = math.sqrt(sum(c * c for c in vec))
            if mag == 0.0:
                raise ValueError("Normal vector must be non-zero")
            normalized_normal = (vec[0] / mag, vec[1] / mag, vec[2] / mag)
        return replace(request, axis=axis, normal=normalized_normal)
