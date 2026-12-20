"""Agent: Scene orchestrator.

Coordinates scene capabilities through contracts only.

Agent layer:
- orchestration only
- zero I/O
- zero business logic
- zero domain computation
- depends only on contracts and taxonomy
"""

from __future__ import annotations

from modules.scene.src.contract_scene_aggregate import ISceneAggregate
from modules.scene.src.contract_scene_protocol import ISceneCleanupProtocol, ISceneInspectionProtocol
from modules.scene.src.taxonomy_scene_vo import SceneCleanupVO, SceneInspectionVO


class SceneOrchestrator(ISceneAggregate):
    """Orchestrates scene inspection and cleanup capabilities."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        inspection: ISceneInspectionProtocol,
        cleanup: ISceneCleanupProtocol,
    ) -> None:
        self._inspection = inspection
        self._cleanup = cleanup

    # ─── Block 2: Module Contract ───
    async def execute(self, request: SceneInspectionVO | SceneCleanupVO) -> SceneInspectionVO | SceneCleanupVO:
        """Dispatch scene operation by request type."""
        if isinstance(request, SceneInspectionVO):
            return await self.get_scene_info(request)
        return await self.cleanup_scene(request)

    async def get_scene_info(self, request: SceneInspectionVO) -> SceneInspectionVO:
        """FR-SCN-001: delegate to inspection capability."""
        return await self._inspection.get_scene_info(request)

    async def cleanup_scene(self, request: SceneCleanupVO) -> SceneCleanupVO:
        """FR-SCN-002: delegate to cleanup capability."""
        return await self._cleanup.cleanup_scene(request)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "SceneOrchestrator()"
