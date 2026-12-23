"""Root: Layout feature DI composition container."""

from __future__ import annotations

import threading

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .agent_layout_orchestrator import LayoutOrchestrator
from .capabilities_layout_cleanup_executor import LayoutCleanupExecutor
from .capabilities_layout_collection_executor import LayoutCollectionExecutor
from .capabilities_layout_deletion_executor import LayoutDeletionExecutor
from .capabilities_layout_inspection_executor import LayoutInspectionExecutor
from .capabilities_layout_placement_executor import LayoutPlacementExecutor
from .capabilities_layout_viewport_executor import LayoutViewportExecutor
from .capabilities_layout_workspace_executor import LayoutWorkspaceExecutor
from .contract_layout_aggregate import ILayoutAggregate


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutContainer:
    """Dependency injection container for the layout feature module."""

    def __init__(
        self,
        code_executor: ICodeExecutionProtocol,
        event_emitter: object | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter
        self._aggregate: ILayoutAggregate | None = None
        # Held only for synchronous in-memory singleton initialization/teardown (no await inside).
        self._lock = threading.Lock()

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    def wire(self) -> None:
        """Wire all 7 layout capability executors to LayoutOrchestrator."""
        self.get_aggregate()

    def get_aggregate(self) -> ILayoutAggregate:
        """Return the assembled ILayoutAggregate singleton (thread-safe)."""
        if self._aggregate is not None:
            return self._aggregate

        with self._lock:
            if self._aggregate is None:
                self._aggregate = LayoutOrchestrator(
                    inspection=LayoutInspectionExecutor(self._code_executor, self._event_emitter),
                    collection=LayoutCollectionExecutor(self._code_executor, self._event_emitter),
                    placement=LayoutPlacementExecutor(self._code_executor, self._event_emitter),
                    deletion=LayoutDeletionExecutor(self._code_executor, self._event_emitter),
                    cleanup=LayoutCleanupExecutor(self._code_executor, self._event_emitter),
                    workspace=LayoutWorkspaceExecutor(self._code_executor, self._event_emitter),
                    viewport=LayoutViewportExecutor(self._code_executor, self._event_emitter),
                )

        return self._aggregate

    @property
    def aggregate(self) -> ILayoutAggregate:
        """Return the assembled ILayoutAggregate."""
        return self.get_aggregate()

    def shutdown(self) -> None:
        """Reset container state."""
        with self._lock:
            self._aggregate = None

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutContainer()"


def create_layout_container(
    code_executor: ICodeExecutionProtocol,
    event_emitter: object | None = None,
) -> LayoutContainer:
    """Factory for LayoutContainer."""
    container = LayoutContainer(code_executor=code_executor, event_emitter=event_emitter)
    container.wire()
    return container


def create_layout_feature(
    code_executor: ICodeExecutionProtocol,
    event_emitter: object | None = None,
) -> ILayoutAggregate:
    """Factory returning the wired ILayoutAggregate."""
    return create_layout_container(code_executor=code_executor, event_emitter=event_emitter).aggregate
