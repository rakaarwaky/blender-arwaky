"""Compositor capability executor for FR-Compositor-001 (Input)."""

from __future__ import annotations

import logging

from .contract_compositor_protocol import ICompositorInputProtocol
from .taxonomy_compositor_constant import ALLOWED_INPUT_NODE_TYPES
from .taxonomy_compositor_event import COMPOSITOR_INPUT_CONFIGURED, CompositorDomainEvent
from .taxonomy_compositor_vo import (
    CompositorGraphVO,
    CompositorInputRequestVO,
    CompositorMutationVO,
)
from .utility_compositor_code_builder import (
    build_input_configure_code,
    build_input_create_code,
    build_input_metadata_code,
    validate_finite_tuple,
    validate_limit,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    parse_compositor_gateway_result,
    parse_compositor_graph_vo,
    parse_compositor_mutation_vo,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CompositorInputExecutor(ICompositorInputProtocol):
    """Execute FR-Compositor-001 input node and metadata operations."""

    def __init__(self, code_executor: object, event_emitter: object | None = None) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_INPUT_NODE_TYPES, "input")
        if request.color is not None:
            validate_finite_tuple(request.color, "color")
        code = build_input_create_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def configure_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure an input node")
        if request.color is not None:
            validate_finite_tuple(request.color, "color")
        code = build_input_configure_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def inspect_input_metadata(self, request: CompositorInputRequestVO) -> CompositorGraphVO:
        validate_limit(request.limit)
        code = build_input_metadata_code(request)
        raw = await self._execute(code)
        return parse_compositor_graph_vo(raw)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str):
        raw = await self._code_executor.execute_blender_code(code)  # type: ignore[attr-defined]
        return parse_compositor_gateway_result(raw)

    async def _emit(self, mutation: CompositorMutationVO) -> None:
        if self._event_emitter is None:
            return
        event = CompositorDomainEvent(
            event_name=COMPOSITOR_INPUT_CONFIGURED,
            subsystem="input",
            changed=mutation.changed,
            node_name=mutation.node_name,
            message=mutation.message,
        )
        try:
            await self._event_emitter.emit(event)  # type: ignore[attr-defined]
        except Exception:
            logger.warning("Failed to emit %s", COMPOSITOR_INPUT_CONFIGURED)
