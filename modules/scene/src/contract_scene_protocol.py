"""Scene domain — merged protocol contracts.

Merged from:
- contract_scene_cleanup_protocol.py (FR-SCN-002: Cleanup scene objects)
- contract_scene_inspection_protocol.py (FR-SCN-001: Inspect scene state)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_scene_vo import SceneCleanupVO, SceneInspectionVO


class ISceneCleanupProtocol(ABC):
    @abstractmethod
    async def cleanup_scene(self, request: SceneCleanupVO) -> SceneCleanupVO: ...


class ISceneInspectionProtocol(ABC):
    @abstractmethod
    async def get_scene_info(self, request: SceneInspectionVO) -> SceneInspectionVO: ...
