"""Root: Modeling feature composition container.

Wires all 10 modeling capabilities to the ModelingOrchestrator agent.
"""

from __future__ import annotations

import threading

from modules.modeling.src.contract_modeling_aggregate import IModelingAggregate
from modules.modeling.src.contract_modeling_protocol import IBlenderCodeExecutorProtocol


class ModelingContainer:
    """DI container for the modeling feature module."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        self._code_executor = code_executor
        self._aggregate: IModelingAggregate | None = None
        self._lock = threading.Lock()

    def get_aggregate(self) -> IModelingAggregate:
        """Return the fully wired IModelingAggregate (thread-safe singleton)."""
        if self._aggregate is not None:
            return self._aggregate
        with self._lock:
            if self._aggregate is None:
                self._aggregate = self._build_orchestrator()
        return self._aggregate

    def _build_orchestrator(self) -> IModelingAggregate:
        from modules.modeling.src.agent_modeling_orchestrator import ModelingOrchestrator
        from modules.modeling.src.capabilities_modeling_cleanup_executor import ModelingCleanupExecutor
        from modules.modeling.src.capabilities_modeling_inspection_executor import ModelingInspectionExecutor
        from modules.modeling.src.capabilities_modeling_mesh_transform_executor import (
            ModelingMeshTransformExecutor,
        )
        from modules.modeling.src.capabilities_modeling_modifier_executor import ModelingModifierExecutor
        from modules.modeling.src.capabilities_modeling_normals_executor import ModelingNormalsExecutor
        from modules.modeling.src.capabilities_modeling_object_transform_executor import (
            ModelingObjectTransformExecutor,
        )
        from modules.modeling.src.capabilities_modeling_primitive_executor import ModelingPrimitiveExecutor
        from modules.modeling.src.capabilities_modeling_topology_executor import ModelingTopologyExecutor
        from modules.modeling.src.capabilities_modeling_uv_layout_executor import ModelingUvLayoutExecutor
        from modules.modeling.src.capabilities_modeling_vertex_attribute_executor import (
            ModelingVertexAttributeExecutor,
        )

        return ModelingOrchestrator(
            inspection=ModelingInspectionExecutor(self._code_executor),
            primitive=ModelingPrimitiveExecutor(self._code_executor),
            topology=ModelingTopologyExecutor(self._code_executor),
            cleanup=ModelingCleanupExecutor(self._code_executor),
            normals=ModelingNormalsExecutor(self._code_executor),
            mesh_transform=ModelingMeshTransformExecutor(self._code_executor),
            object_transform=ModelingObjectTransformExecutor(self._code_executor),
            modifier=ModelingModifierExecutor(self._code_executor),
            uv_layout=ModelingUvLayoutExecutor(self._code_executor),
            vertex_attribute=ModelingVertexAttributeExecutor(self._code_executor),
        )

    def shutdown(self) -> None:
        """Reset container state (thread-safe)."""
        with self._lock:
            self._aggregate = None


def create_modeling_feature(code_executor: IBlenderCodeExecutorProtocol) -> IModelingAggregate:
    """Create and wire the modeling feature aggregate."""
    return ModelingContainer(code_executor).get_aggregate()
