"""Rigging domain contract: rigging aggregate facade.

FR-Rigging-001: Armature
FR-Rigging-002: Bone Collections
FR-Rigging-003: Pose
FR-Rigging-004: Constraint
FR-Rigging-005: Shape Key
FR-Rigging-006: Deformation

Agent implements this aggregate.
Surface layers depend on this facade.
"""

from __future__ import annotations

from .contract_rigging_protocol import (
    IRiggingArmatureProtocol,
    IRiggingBoneCollectionProtocol,
    IRiggingConstraintProtocol,
    IRiggingDeformationProtocol,
    IRiggingPoseProtocol,
    IRiggingShapeKeyProtocol,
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


class IRiggingAggregate(
    IRiggingArmatureProtocol,
    IRiggingBoneCollectionProtocol,
    IRiggingPoseProtocol,
    IRiggingConstraintProtocol,
    IRiggingShapeKeyProtocol,
    IRiggingDeformationProtocol,
):
    """Facade for rigging feature behavior across all six subsystems."""


RiggingArmatureRequest = RiggingArmatureRequestVO
RiggingBoneCollectionRequest = RiggingBoneCollectionRequestVO
RiggingConstraintRequest = RiggingConstraintRequestVO
RiggingDeformationRequest = RiggingDeformationRequestVO
RiggingPoseRequest = RiggingPoseRequestVO
RiggingShapeKeyRequest = RiggingShapeKeyRequestVO
RiggingArmatureResult = ArmatureStateVO
RiggingDeformationResult = DeformationStateVO
RiggingMutationResult = RiggingMutationVO
