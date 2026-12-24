"""Composition root for the Rigging and Deformation AES feature."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .agent_rigging_orchestrator import RiggingOrchestrator
    from .contract_rigging_protocol import (
        RiggingCodeExecutorProtocol,
        RiggingEventEmitterProtocol,
    )


class RiggingContainer:
    """Wire the six rigging subsystem executors to the Rigging agent."""

    def __init__(
        self,
        code_executor: RiggingCodeExecutorProtocol,
        event_emitter: RiggingEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter
        self._lock = threading.Lock()
        self._orchestrator: RiggingOrchestrator | None = None

    def get_orchestrator(self) -> RiggingOrchestrator:
        """Return the fully wired RiggingOrchestrator singleton."""
        if self._orchestrator is not None:
            return self._orchestrator

        with self._lock:
            if self._orchestrator is not None:
                return self._orchestrator

            from .agent_rigging_orchestrator import RiggingOrchestrator
            from .capabilities_rigging_armature_executor import RiggingArmatureExecutor
            from .capabilities_rigging_bone_collection_executor import RiggingBoneCollectionExecutor
            from .capabilities_rigging_constraint_executor import RiggingConstraintExecutor
            from .capabilities_rigging_deformation_executor import RiggingDeformationExecutor
            from .capabilities_rigging_pose_executor import RiggingPoseExecutor
            from .capabilities_rigging_shape_key_executor import RiggingShapeKeyExecutor

            self._orchestrator = RiggingOrchestrator(
                armature=RiggingArmatureExecutor(self._code_executor, self._event_emitter),
                bone_collection=RiggingBoneCollectionExecutor(self._code_executor, self._event_emitter),
                pose=RiggingPoseExecutor(self._code_executor, self._event_emitter),
                constraint=RiggingConstraintExecutor(self._code_executor, self._event_emitter),
                shape_key=RiggingShapeKeyExecutor(self._code_executor, self._event_emitter),
                deformation=RiggingDeformationExecutor(self._code_executor, self._event_emitter),
            )

        return self._orchestrator

    @property
    def aggregate(self) -> RiggingOrchestrator:
        return self.get_orchestrator()


def create_rigging_feature(
    code_executor: RiggingCodeExecutorProtocol,
    event_emitter: RiggingEventEmitterProtocol | None = None,
) -> RiggingOrchestrator:
    """Create the fully wired Rigging feature aggregate."""
    return RiggingContainer(code_executor=code_executor, event_emitter=event_emitter).aggregate
