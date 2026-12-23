"""Compositor capability executor for FR-Compositor-007 (Graph)."""

from __future__ import annotations

from dataclasses import replace

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorGraphProtocol,
)
from .taxonomy_compositor_constant import ALL_ALLOWED_NODE_TYPES, ALLOWED_EFFECT_OPERATIONS
from .taxonomy_compositor_event import COMPOSITOR_GRAPH_MUTATED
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
    emit_compositor_event,
    execute_compositor_code,
    parse_compositor_graph_vo,
    parse_compositor_mutation_vo,
)


# ─── Block 1: Module Declaration ───
class CompositorGraphExecutor(ICompositorGraphProtocol):
    """Execute FR-Compositor-007 graph inspection, linking, effects, and group operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def inspect_nodes(self, request: CompositorGraphRequestVO) -> CompositorGraphVO:
        limit = validate_limit(request.limit)
        code = build_inspect_nodes_code(limit)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        return parse_compositor_graph_vo(raw)

    async def configure(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        code = build_configure_graph_code(request.use_nodes)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw, default_changed=False)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_GRAPH_MUTATED,
            "graph",
            mutation,
        )
        return mutation

    async def set_link(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        if not (request.from_node and request.from_socket and request.to_node and request.to_socket):
            raise ValueError("from_node, from_socket, to_node, and to_socket are required")
        code = build_set_link_code(request.from_node, request.from_socket, request.to_node, request.to_socket)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw, default_changed=False)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_GRAPH_MUTATED,
            "graph",
            mutation,
        )
        return mutation

    async def manage_compositor_effect(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        normalized = self._validate_effect_request(request)
        code = build_manage_effect_code(normalized)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_GRAPH_MUTATED,
            "graph",
            mutation,
        )
        return mutation

    async def instantiate_node_group(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        if not request.node_tree_name:
            raise ValueError("node_tree_name is required to instantiate a compositor node group")
        code = build_instantiate_node_group_code(request)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_GRAPH_MUTATED,
            "graph",
            mutation,
        )
        return mutation

    async def create_generic_node(self, node_type: str, node_name: str | None = None) -> CompositorMutationVO:
        """Create any allow-listed compositor node (legacy create_compositor_node support)."""
        resolved = str(node_type)
        if resolved not in ALL_ALLOWED_NODE_TYPES:
            raise ValueError(f"Unsupported compositor node type: {resolved}. Allowed: {sorted(ALL_ALLOWED_NODE_TYPES)}")
        code = build_create_generic_node_code(resolved, node_name)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_GRAPH_MUTATED,
            "graph",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_effect_request(self, request: CompositorGraphRequestVO) -> CompositorGraphRequestVO:
        op = str(request.effect_operation or "").lower()
        if op not in ALLOWED_EFFECT_OPERATIONS:
            raise ValueError(
                f"Unsupported compositor effect operation: {op}. Allowed: {sorted(ALLOWED_EFFECT_OPERATIONS)}"
            )
        if op != "add" and not request.effect_name:
            raise ValueError(f"effect_name is required for compositor effect operation '{op}'")
        if op == "move_to_index" and (request.target_index is None or int(request.target_index) < 0):
            raise ValueError("target_index must be a non-negative integer for 'move_to_index'")
        return replace(request, effect_operation=op)
