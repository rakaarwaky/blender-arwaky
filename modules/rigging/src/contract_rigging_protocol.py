"""Rigging domain contract: six subsystem protocol interfaces (ABCs)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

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


@runtime_checkable
class RiggingCodeExecutorProtocol(Protocol):
    """Executor seam: run bounded Blender Python code through an active bridge."""

    async def execute_blender_code(self, code: str) -> dict[str, object]: ...


@runtime_checkable
class RiggingEventEmitterProtocol(Protocol):
    """Emitter seam: publish rigging domain events after successful mutations."""

    async def emit(self, event: object) -> None: ...


class IRiggingArmatureProtocol(ABC):
    """FR-Rigging-001: Armature inspection, creation, and edit-bone configuration."""

    @abstractmethod
    async def inspect_armature(self, object_name: str, limit: int = 100) -> ArmatureStateVO: ...

    @abstractmethod
    async def create_armature(self, request: RiggingArmatureRequestVO) -> RiggingMutationVO: ...

    @abstractmethod
    async def configure_edit_bone(self, request: RiggingArmatureRequestVO) -> RiggingMutationVO: ...


class IRiggingBoneCollectionProtocol(ABC):
    """FR-Rigging-002: Bone collections, membership assignment, and display colors."""

    @abstractmethod
    async def configure_bone_collection(self, request: RiggingBoneCollectionRequestVO) -> RiggingMutationVO: ...

    @abstractmethod
    async def assign_bone_to_collection(self, request: RiggingBoneCollectionRequestVO) -> RiggingMutationVO: ...

    @abstractmethod
    async def set_bone_color(self, request: RiggingBoneCollectionRequestVO) -> RiggingMutationVO: ...


class IRiggingPoseProtocol(ABC):
    """FR-Rigging-003: Pose-bone transforms, reset, and pose-library application."""

    @abstractmethod
    async def set_pose_bone_transform(self, request: RiggingPoseRequestVO) -> RiggingMutationVO: ...

    @abstractmethod
    async def reset_pose(self, request: RiggingPoseRequestVO) -> RiggingMutationVO: ...

    @abstractmethod
    async def apply_pose_library(self, request: RiggingPoseRequestVO) -> RiggingMutationVO: ...


class IRiggingConstraintProtocol(ABC):
    """FR-Rigging-004: Bounded bone constraint configuration."""

    @abstractmethod
    async def configure_bone_constraint(self, request: RiggingConstraintRequestVO) -> RiggingMutationVO: ...


class IRiggingShapeKeyProtocol(ABC):
    """FR-Rigging-005: Bounded mesh shape key configuration."""

    @abstractmethod
    async def configure_shape_key(self, request: RiggingShapeKeyRequestVO) -> RiggingMutationVO: ...


class IRiggingDeformationProtocol(ABC):
    """FR-Rigging-006: Deformation inspection and explicit armature modifier binding."""

    @abstractmethod
    async def get_deformation_state(self, object_name: str) -> DeformationStateVO: ...

    @abstractmethod
    async def bind_armature_modifier(self, request: RiggingDeformationRequestVO) -> RiggingMutationVO: ...
