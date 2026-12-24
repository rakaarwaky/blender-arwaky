"""Rigging and deformation agent orchestrator.

Agent layer:
- orchestration only
- zero I/O
- zero business logic
- zero domain computation
- depends only on contracts and taxonomy
"""

from __future__ import annotations

from modules.rigging.src.contract_rigging_aggregate import IRiggingAggregate
from modules.rigging.src.contract_rigging_protocol import (
    IRiggingArmatureProtocol,
    IRiggingBoneCollectionProtocol,
    IRiggingConstraintProtocol,
    IRiggingDeformationProtocol,
    IRiggingPoseProtocol,
    IRiggingShapeKeyProtocol,
)
from modules.rigging.src.taxonomy_rigging_vo import (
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


# ─── Block 1: Module Declaration ───
class RiggingOrchestrator(IRiggingAggregate):
    """Coordinate rigging operations across six subsystem protocols."""

    def __init__(
        self,
        armature: IRiggingArmatureProtocol,
        bone_collection: IRiggingBoneCollectionProtocol,
        pose: IRiggingPoseProtocol,
        constraint: IRiggingConstraintProtocol,
        shape_key: IRiggingShapeKeyProtocol,
        deformation: IRiggingDeformationProtocol,
    ) -> None:
        self._armature = armature
        self._bone_collection = bone_collection
        self._pose = pose
        self._constraint = constraint
        self._shape_key = shape_key
        self._deformation = deformation

    # ─── Block 2: Module Contract ───
    async def inspect_armature(self, object_name: str, limit: int = 100) -> ArmatureStateVO:
        return await self._armature.inspect_armature(object_name, limit)

    async def create_armature(self, request: RiggingArmatureRequestVO) -> RiggingMutationVO:
        return await self._armature.create_armature(request)

    async def configure_edit_bone(self, request: RiggingArmatureRequestVO) -> RiggingMutationVO:
        return await self._armature.configure_edit_bone(request)

    async def configure_bone_collection(self, request: RiggingBoneCollectionRequestVO) -> RiggingMutationVO:
        return await self._bone_collection.configure_bone_collection(request)

    async def assign_bone_to_collection(self, request: RiggingBoneCollectionRequestVO) -> RiggingMutationVO:
        return await self._bone_collection.assign_bone_to_collection(request)

    async def set_bone_color(self, request: RiggingBoneCollectionRequestVO) -> RiggingMutationVO:
        return await self._bone_collection.set_bone_color(request)

    async def set_pose_bone_transform(self, request: RiggingPoseRequestVO) -> RiggingMutationVO:
        return await self._pose.set_pose_bone_transform(request)

    async def reset_pose(self, request: RiggingPoseRequestVO) -> RiggingMutationVO:
        return await self._pose.reset_pose(request)

    async def apply_pose_library(self, request: RiggingPoseRequestVO) -> RiggingMutationVO:
        return await self._pose.apply_pose_library(request)

    async def configure_bone_constraint(self, request: RiggingConstraintRequestVO) -> RiggingMutationVO:
        return await self._constraint.configure_bone_constraint(request)

    async def configure_shape_key(self, request: RiggingShapeKeyRequestVO) -> RiggingMutationVO:
        return await self._shape_key.configure_shape_key(request)

    async def get_deformation_state(self, object_name: str) -> DeformationStateVO:
        return await self._deformation.get_deformation_state(object_name)

    async def bind_armature_modifier(self, request: RiggingDeformationRequestVO) -> RiggingMutationVO:
        return await self._deformation.bind_armature_modifier(request)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"
