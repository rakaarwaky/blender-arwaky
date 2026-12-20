"""Compositor capability executor for FR-Compositor-008 (Routing)."""

from __future__ import annotations

import logging
import math
from typing import Any

from .contract_compositor_protocol import ICompositorRoutingProtocol
from .taxonomy_compositor_constant import ALLOWED_ROUTING_NODE_TYPES, ALLOWED_SPLIT_AXES
from .taxonomy_compositor_event import COMPOSITOR_ROUTING_CONFIGURED, CompositorDomainEvent
from .taxonomy_compositor_vo import CompositorMutationVO, CompositorRoutingRequestVO
from .utility_compositor_code_builder import (
    build_routing_code,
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
class CompositorRoutingExecutor(ICompositorRoutingProtocol):
    """Execute FR-Compositor-008 flow-control, view-switch, and tracking routing operations."""

    def __init__(self, code_executor: Any, event_emitter: Any | None = None) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_ROUTING_NODE_TYPES, "routing")
        self._validate_params(request)
        code = build_routing_code(request, create=True)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def configure_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure a routing node")
        self._validate_params(request)
        code = build_routing_code(request, create=False)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_params(self, request: CompositorRoutingRequestVO) -> None:
        if request.axis is not None and request.axis not in ALLOWED_SPLIT_AXES:
            raise ValueError(f"Unsupported split axis: {request.axis}")
        if request.factor is not None:
            fac = validate_finite(request.factor, "factor")
            if not 0.0 <= fac <= 1.0:
                raise ValueError("CompositorNodeSplit factor must be in [0, 1]")
        if request.normal is not None:
            vec = validate_finite_tuple(request.normal, "normal")
            if math.sqrt(sum(c * c for c in vec)) == 0.0:
                raise ValueError("Normal vector must be non-zero")

    async def _execute(self, code: str):
        raw = await self._code_executor.execute_blender_code(code)
        return parse_compositor_gateway_result(raw)

    async def _emit(self, mutation: CompositorMutationVO) -> None:
        if self._event_emitter is None:
            return
        event = CompositorDomainEvent(
            event_name=COMPOSITOR_ROUTING_CONFIGURED,
            subsystem="routing",
            changed=mutation.changed,
            node_name=mutation.node_name,
            message=mutation.message,
        )
        try:
            await self._event_emitter.emit(event)
        except Exception:
            logger.warning("Failed to emit %s", COMPOSITOR_ROUTING_CONFIGURED)
