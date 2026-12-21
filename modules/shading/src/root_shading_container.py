"""Root: Shading feature composition container."""

from __future__ import annotations

import logging

from .agent_shading_orchestrator import ShadingOrchestrator
from .capabilities_shading_graph_executor import ShadingGraphExecutor
from .capabilities_shading_light_linking_executor import ShadingLightLinkingExecutor
from .capabilities_shading_material_executor import ShadingMaterialExecutor
from .capabilities_shading_slot_executor import ShadingSlotExecutor
from .capabilities_shading_surface_executor import ShadingSurfaceExecutor
from .contract_shading_protocol import IShadingCodeExecutorProtocol

logger = logging.getLogger("BlenderMCPServer")


class ShadingContainer:
    """Dependency injection container for the Shading feature module."""

    def __init__(self, code_executor: IShadingCodeExecutorProtocol) -> None:
        self._code_executor = code_executor
        self._orchestrator: ShadingOrchestrator | None = None
        self._wired: bool = False

    def wire(self) -> None:
        """Wire the 5 shading capability executors to ShadingOrchestrator."""
        if self._wired:
            return
        self._orchestrator = ShadingOrchestrator(
            material_cap=ShadingMaterialExecutor(self._code_executor),
            slot_cap=ShadingSlotExecutor(self._code_executor),
            graph_cap=ShadingGraphExecutor(self._code_executor),
            surface_cap=ShadingSurfaceExecutor(self._code_executor),
            light_linking_cap=ShadingLightLinkingExecutor(self._code_executor),
        )
        self._wired = True
        logger.info("Shading feature module wired successfully (5 capabilities)")

    @property
    def aggregate(self) -> ShadingOrchestrator:
        if not self._wired or self._orchestrator is None:
            raise RuntimeError("ShadingContainer not wired — call wire() first")
        return self._orchestrator


def create_shading_feature(code_executor: IShadingCodeExecutorProtocol) -> ShadingOrchestrator:
    """Factory function to create and wire the Shading feature module."""
    container = ShadingContainer(code_executor)
    container.wire()
    return container.aggregate
