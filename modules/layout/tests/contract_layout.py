"""Contract tests for modules/layout: verify protocol and aggregate implementations."""

from __future__ import annotations

from modules.layout.src import (
    ILayoutAggregate,
    ILayoutCleanupProtocol,
    ILayoutCollectionProtocol,
    ILayoutDeletionProtocol,
    ILayoutInspectionProtocol,
    ILayoutPlacementProtocol,
    ILayoutViewportProtocol,
    ILayoutWorkspaceProtocol,
    LayoutOrchestrator,
    create_layout_feature,
)
from modules.layout.src.capabilities_layout_cleanup_executor import LayoutCleanupExecutor
from modules.layout.src.capabilities_layout_collection_executor import LayoutCollectionExecutor
from modules.layout.src.capabilities_layout_deletion_executor import LayoutDeletionExecutor
from modules.layout.src.capabilities_layout_inspection_executor import LayoutInspectionExecutor
from modules.layout.src.capabilities_layout_placement_executor import LayoutPlacementExecutor
from modules.layout.src.capabilities_layout_viewport_executor import LayoutViewportExecutor
from modules.layout.src.capabilities_layout_workspace_executor import LayoutWorkspaceExecutor


class _DummyExecutor:
    async def execute_blender_code(self, _request: object) -> dict[str, object]:
        return {}


def test_layout_protocol_and_aggregate_contracts() -> None:
    exec_ = _DummyExecutor()
    assert issubclass(LayoutOrchestrator, ILayoutAggregate)
    assert issubclass(LayoutInspectionExecutor, ILayoutInspectionProtocol)
    assert issubclass(LayoutCollectionExecutor, ILayoutCollectionProtocol)
    assert issubclass(LayoutPlacementExecutor, ILayoutPlacementProtocol)
    assert issubclass(LayoutDeletionExecutor, ILayoutDeletionProtocol)
    assert issubclass(LayoutCleanupExecutor, ILayoutCleanupProtocol)
    assert issubclass(LayoutWorkspaceExecutor, ILayoutWorkspaceProtocol)
    assert issubclass(LayoutViewportExecutor, ILayoutViewportProtocol)
    assert isinstance(create_layout_feature(exec_), ILayoutAggregate)
