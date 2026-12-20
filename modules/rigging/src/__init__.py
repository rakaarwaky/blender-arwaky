"""Rigging and deformation feature module — AES implementation."""

from .agent_rigging_orchestrator import RiggingOrchestrator
from .contract_rigging_aggregate import IRiggingAggregate
from .contract_rigging_protocol import (
    IRiggingArmatureProtocol,
    IRiggingBoneCollectionProtocol,
    IRiggingConstraintProtocol,
    IRiggingDeformationProtocol,
    IRiggingPoseProtocol,
    IRiggingShapeKeyProtocol,
)
from .root_rigging_container import (
    RiggingContainer,
    create_rigging_container,
    create_rigging_feature,
)
from .taxonomy_rigging_vo import (
    ArmatureStateVO,
    DeformationStateVO,
    RiggingArmatureRequestVO,
    RiggingBoneCollectionRequestVO,
    RiggingConstraintRequestVO,
    RiggingDeformationRequestVO,
    RiggingMutationVO,
    RiggingPoseRequestVO,
    RiggingShapeKeyRequestVO,
)

__all__ = [
    "ArmatureStateVO",
    "DeformationStateVO",
    "IRiggingAggregate",
    "IRiggingArmatureProtocol",
    "IRiggingBoneCollectionProtocol",
    "IRiggingConstraintProtocol",
    "IRiggingDeformationProtocol",
    "IRiggingPoseProtocol",
    "IRiggingShapeKeyProtocol",
    "RiggingArmatureRequestVO",
    "RiggingBoneCollectionRequestVO",
    "RiggingConstraintRequestVO",
    "RiggingContainer",
    "RiggingDeformationRequestVO",
    "RiggingMutationVO",
    "RiggingOrchestrator",
    "RiggingPoseRequestVO",
    "RiggingShapeKeyRequestVO",
    "create_rigging_container",
    "create_rigging_feature",
]
