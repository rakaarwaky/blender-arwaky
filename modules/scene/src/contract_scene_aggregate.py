"""Scene domain contract: scene aggregate.

Agent implements this aggregate.
Surface layers depend on this facade.
"""

from __future__ import annotations

from .contract_scene_protocol import ISceneCleanupProtocol, ISceneInspectionProtocol
from .taxonomy_scene_vo import SceneCleanupVO, SceneInspectionVO


class ISceneAggregate(ISceneInspectionProtocol, ISceneCleanupProtocol):
    """Facade for scene feature behavior.

    Combines:
    - FR-SCN-001 inspection (get_scene_info)
    - FR-SCN-002 cleanup (cleanup_scene)
    """

    async def execute(self, request: SceneInspectionVO | SceneCleanupVO) -> SceneInspectionVO | SceneCleanupVO:
        """Dispatch scene operation by request type."""
        if isinstance(request, SceneInspectionVO):
            return await self.get_scene_info(request)
        return await self.cleanup_scene(request)
