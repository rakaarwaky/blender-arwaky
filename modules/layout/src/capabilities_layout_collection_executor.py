"""Capability: Layout collection hierarchy executor (FR-Layout-002)."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_layout_protocol import ILayoutCollectionProtocol
from .taxonomy_layout_error import LayoutExecutionError
from .taxonomy_layout_event import CollectionUpdatedEvent
from .taxonomy_layout_vo import CollectionHierarchyRequestVO, LayoutMutationVO
from .utility_layout_code_builder import (
    build_collection_visibility_code,
    build_create_collection_code,
    build_link_to_collection_code,
    build_set_parent_code,
)
from .utility_layout_result_parser import parse_layout_mutation

logger = logging.getLogger(__name__)


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutCollectionExecutor(ILayoutCollectionProtocol):
    """Capability executor for FR-Layout-002: collection hierarchy and parenting."""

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
        """Create a named collection and link it to scene or parent collection."""
        code = build_create_collection_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, request.collection_name, "Collection created")
        await self._emit(CollectionUpdatedEvent(target_name=result.target_name))
        return result

    async def link_to_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Link or unlink objects to a target collection."""
        code = build_link_to_collection_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, request.collection_name, "Collection links updated")
        await self._emit(CollectionUpdatedEvent(target_name=result.target_name))
        return result

    async def set_parent(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Set object parent-child relationship with cycle prevention."""
        code = build_set_parent_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, str(request.object_name or ""), "Object parent updated")
        await self._emit(CollectionUpdatedEvent(target_name=result.target_name))
        return result

    async def set_collection_visibility(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Toggle collection viewport and render visibility."""
        code = build_collection_visibility_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, request.collection_name, "Collection visibility updated")
        await self._emit(CollectionUpdatedEvent(target_name=result.target_name))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _execute_code(self, code: PythonCode) -> object:
        try:
            outcome = self._code_executor.execute_blender_code(code)
            if inspect.isawaitable(outcome):
                return await outcome
            return outcome
        except (ValueError, RuntimeError):
            raise
        except Exception as exc:
            logger.exception("Layout collection gateway failure")
            raise LayoutExecutionError(f"Layout collection operation failed: {exc}") from exc

    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None and hasattr(self._event_emitter, "emit"):
            try:
                res = self._event_emitter.emit(event)
                if inspect.isawaitable(res):
                    await res
            except Exception:
                logger.warning("Failed to emit %s", type(event).__name__)

    def __repr__(self) -> str:
        return "LayoutCollectionExecutor()"
