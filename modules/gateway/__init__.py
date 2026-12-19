"""Gateway module — Blender connection, transport, queue, and raw code execution.

Layers:
  - Taxonomy (shared/src/gateway/)   → VOs, Errors
  - Contract (shared/src/gateway/)   → 5 protocols (connection, maintenance,
                                        transport, scene queue, code execution)
  - Capabilities (5 executors)       → One per FR-GWY operation
  - Agent                            → GatewayOrchestrator (Aggregate facade)
  - Root                             → GatewayContainer (DI wiring)
"""

from .src.agent_gateway_orchestrator import GatewayOrchestrator
from .src.capabilities_code_execution_adapter import CodeExecutionAdapter
from .src.capabilities_code_execution_executor import CodeExecutionExecutor
from .src.capabilities_connection_maintenance import MaintenanceExecutor
from .src.capabilities_connection_executor import ConnectionExecutor
from .src.capabilities_blender_connection import BlenderConnection
from .src.capabilities_blender_command_adapter import BlenderCommandAdapter
from .src.capabilities_transport_executor import TransportExecutor
from .src.capabilities_scene_queue import SceneQueueExecutor
from .src.capabilities_operation_queue import OperationQueue, OperationState

__all__ = [
    "GatewayOrchestrator",
    "BlenderConnection",
    "ConnectionExecutor",
    "MaintenanceExecutor",
    "BlenderCommandAdapter",
    "TransportExecutor",
    "SceneQueueExecutor",
    "OperationQueue",
    "OperationState",
    "CodeExecutionAdapter",
    "CodeExecutionExecutor",
]
