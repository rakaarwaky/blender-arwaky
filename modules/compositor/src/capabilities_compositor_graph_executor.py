"""Compositor capability executor for FR-Compositor-007 (Graph)."""

from __future__ import annotations

import logging
from typing import Any

from .contract_compositor_protocol import ICompositorGraphProtocol
from .taxonomy_compositor_constant import ALL_ALLOWED_NODE_TYPES, ALLOWED_EFFECT_OPERATIONS
from .taxonomy_compositor_event import COMPOSITOR_GRAPH_MUTATED, CompositorDomainEvent
from .taxonomy_compositor_vo import (
    CompositorGraphRequestVO,
    CompositorGraphVO,
    CompositorMutationVO,
)
from .utility_compositor_code_builder import (
    build_configure_graph_code,
    build_create_generic_node_code,
    build_inspect_nodes_code,
    build_instantiate_node_group_code,
    build_manage_effect_code,
    build_set_link_code,
    validate_limit,
)
from .utility_compositor_result_parser import (
    parse_compositor_gateway_result,
    parse_compositor_graph_vo,
    parse_compositor_mutation_vo,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CompositorGraphExecutor(ICompositorGraphProtocol):
    """Execute FR-Compositor-007 graph inspection, linking, effects, and group operations."""

    def __init__(self, code_executor: Any, event_emitter: Any | None = None) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def inspect_nodes(self, request: CompositorGraphRequestVO) -> CompositorGraphVO:
        limit = validate_limit(request.limit)
        code = build_inspect_nodes_code(limit)
        raw = await self._execute(code)
        return parse_compositor_graph_vo(raw)

    async def configure(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        code = build_configure_graph_code(request.use_nodes)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw, default_changed=False)
        await self._emit(mutation)
        return mutation

    async def set_link(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        if not (request.from_node and request.from_socket and request.to_node and request.to_socket):
            raise ValueError("from_node, from_socket, to_node, and to_socket are required")
        code = build_set_link_code(request.from_node, request.from_socket, request.to_node, request.to_socket)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw, default_changed=False)
        await self._emit(mutation)
        return mutation

    async def manage_compositor_effect(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        op = str(request.effect_operation or "")
        if op not in ALLOWED_EFFECT_OPERATIONS:
            raise ValueError(f"Unsupported compositor effect operation: {op}")
        code = build_manage_effect_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def instantiate_node_group(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        if not request.node_tree_name:
            raise ValueError("node_tree_name is required to instantiate a compositor node group")
        code = build_instantiate_node_group_code(request)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    async def create_generic_node(self, node_type: str, node_name: str | None = None) -> CompositorMutationVO:
        """Create any allow-listed compositor node (legacy create_compositor_node support)."""
        resolved = str(node_type)
        if resolved not in ALL_ALLOWED_NODE_TYPES:
            raise ValueError(f"Unsupported compositor node type: {resolved}")
        code = build_create_generic_node_code(resolved, node_name)
        raw = await self._execute(code)
        mutation = parse_compositor_mutation_vo(raw)
        await self._emit(mutation)
        return mutation

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str):
        raw = await self._code_executor.execute_blender_code(code)
        return parse_compositor_gateway_result(raw)

    async def _emit(self, mutation: CompositorMutationVO) -> None:
        if self._event_emitter is None:
            return
        event = CompositorDomainEvent(
            event_name=COMPOSITOR_GRAPH_MUTATED,
            subsystem="graph",
            changed=mutation.changed,
            node_name=mutation.node_name,
            message=mutation.message,
        )
        try:
            await self._event_emitter.emit(event)
        except Exception:
            logger.warning("Failed to emit %s", COMPOSITOR_GRAPH_MUTATED)
