"""Capability: Layout collection hierarchy executor (FR-Layout-002)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutCollectionProtocol
from .taxonomy_layout_event import CollectionUpdatedEvent
from .taxonomy_layout_vo import CollectionHierarchyRequestVO, LayoutMutationVO
from .utility_layout_code_builder import (
    build_collection_visibility_code,
    build_create_collection_code,
    build_link_to_collection_code,
    build_set_parent_code,
)
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_layout_mutation


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutCollectionExecutor(ILayoutCollectionProtocol):
    """Capability executor for FR-Layout-002: collections and parenting."""

    def __init__(
        self,
        code_executor: ICodeExecutionProtocol,
        event_emitter: object | None = None,
    ) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def create_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Create or reuse a collection and link it under parent or scene root."""
        code = build_create_collection_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Collection creation")
        result = parse_layout_mutation(raw, request.collection_name, "Collection created")
        await emit_layout_event(self._event_emitter, CollectionUpdatedEvent(target_name=result.target_name))
        return result

    async def link_to_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Link or unlink objects in a target collection."""
        code = build_link_to_collection_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Collection link")
        result = parse_layout_mutation(raw, request.collection_name, "Collection links updated")
        await emit_layout_event(self._event_emitter, CollectionUpdatedEvent(target_name=result.target_name))
        return result

    async def set_parent(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Set or clear an object's parent object."""
        code = build_set_parent_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Set parent")
        result = parse_layout_mutation(raw, str(request.object_name or ""), "Object parent updated")
        await emit_layout_event(self._event_emitter, CollectionUpdatedEvent(target_name=result.target_name))
        return result

    async def set_collection_visibility(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Set viewport and/or render visibility for a collection."""
        code = build_collection_visibility_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Collection visibility")
        result = parse_layout_mutation(raw, request.collection_name, "Collection visibility updated")
        await emit_layout_event(self._event_emitter, CollectionUpdatedEvent(target_name=result.target_name))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutCollectionExecutor()"
