"""Gateway domain — re-exports for contract protocols and taxonomy types."""

from .agent_gateway_orchestrator import GatewayOrchestrator
from .capabilities_socket_client import BlenderSocketClient
from .contract_code_execution_protocol import ICodeExecutionProtocol
from .contract_connection_protocol import IConnectionProtocol
from .contract_maintenance_protocol import IConnectionMaintenanceProtocol
from .contract_scene_queue_protocol import ISceneQueueProtocol
from .contract_transport_protocol import ITransportProtocol
from .taxonomy_gateway_error import (
    AuthenticationError,
    ChannelConflictError,
    ConnectionError,
    GatewayError,
    GatewayExecutionError,
    GatewayProviderError,
    GatewayValidationError,
    PayloadLimitError,
    ProtocolVersionMismatchError,
    SecurityViolationError,
    TimeoutError,
    TransportParseError,
)
from .taxonomy_gateway_vo import (
    CodeExecutionOutcomeVO,
    CodeExecutionVO,
    ConnectionConfigVO,
    ConnectionOutcomeVO,
    ConnectionState,
    ConnectionStatusVO,
    QueueStatusVO,
    SceneOperationOutcomeVO,
    SceneOperationVO,
    TransportMessageVO,
    TransportOutcomeVO,
    TransportType,
)

__all__ = [
    "GatewayOrchestrator",
    "AuthenticationError",
    "BlenderSocketClient",
    "ChannelConflictError",
    "CodeExecutionOutcomeVO",
    "ICodeExecutionProtocol",
    "CodeExecutionVO",
    "ConnectionConfigVO",
    "ConnectionError",
    "IConnectionMaintenanceProtocol",
    "ConnectionOutcomeVO",
    "IConnectionProtocol",
    "ConnectionState",
    "ConnectionStatusVO",
    "GatewayError",
    "GatewayExecutionError",
    "GatewayProviderError",
    "GatewayValidationError",
    "PayloadLimitError",
    "ProtocolVersionMismatchError",
    "QueueStatusVO",
    "SceneOperationOutcomeVO",
    "SceneOperationProtocol",
    "SceneOperationVO",
    "ISceneQueueProtocol",
    "SecurityViolationError",
    "TimeoutError",
    "TransportMessageVO",
    "TransportOutcomeVO",
    "TransportParseError",
    "ITransportProtocol",
    "TransportType",
]
