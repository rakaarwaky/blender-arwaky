"""Rigging and deformation value objects shared across AES layers."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ArmatureStateVO:
    object_name: str
    bone_count: int
    bones: tuple[dict[str, object], ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RiggingMutationVO:
    object_name: str | None
    changed: bool
    operation: str
    bone_name: str | None = None
    constraint_name: str | None = None
    shape_key_name: str | None = None
    collection_name: str | None = None
    modifier_name: str | None = None
    message: str = ""


@dataclass(frozen=True)
class DeformationStateVO:
    object_name: str
    armature_modifiers: tuple[dict[str, object], ...] = field(default_factory=tuple)
    constraints: tuple[dict[str, object], ...] = field(default_factory=tuple)
    shape_keys: tuple[dict[str, object], ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RiggingArmatureRequestVO:
    armature_name: str
    operation: str = "add"
    bone_name: str | None = None
    new_bone_name: str | None = None
    parent_name: str | None = None
    head: tuple[float, float, float] | list[float] | None = None
    tail: tuple[float, float, float] | list[float] | None = None
    roll: float = 0.0
    use_deform: bool = True
    limit: int = 100
    subdivide_cuts: int = 1


@dataclass(frozen=True)
class RiggingBoneCollectionRequestVO:
    armature_name: str
    collection_name: str | None = None
    operation: str = "create"
    new_collection_name: str | None = None
    bone_name: str | None = None
    bone_names: tuple[str, ...] | list[str] = field(default_factory=tuple)
    assign: bool = True
    is_visible: bool = True
    palette: str | None = None
    custom_color: tuple[float, float, float] | list[float] | None = None


@dataclass(frozen=True)
class RiggingPoseRequestVO:
    armature_name: str
    bone_name: str | None = None
    location: tuple[float, float, float] | list[float] | None = None
    rotation_euler: tuple[float, float, float] | list[float] | None = None
    rotation_quaternion: tuple[float, float, float, float] | list[float] | None = None
    rotation_axis_angle: tuple[float, float, float, float] | list[float] | None = None
    scale: tuple[float, float, float] | list[float] | None = None
    rotation_mode: str | None = None
    reset: bool = False
    pose_asset_name: str | None = None
    blend_factor: float = 1.0


@dataclass(frozen=True)
class RiggingConstraintRequestVO:
    armature_name: str
    bone_name: str
    constraint_type: str
    enabled: bool = True
    constraint_name: str | None = None
    target_object: str | None = None
    subtarget: str | None = None
    influence: float = 1.0
    chain_count: int | None = None
    pole_target: str | None = None
    pole_subtarget: str | None = None


@dataclass(frozen=True)
class RiggingShapeKeyRequestVO:
    object_name: str
    shape_key_name: str
    enabled: bool = True
    value: float = 0.0
    slider_min: float = 0.0
    slider_max: float = 1.0


@dataclass(frozen=True)
class RiggingDeformationRequestVO:
    object_name: str
    armature_name: str | None = None
    modifier_name: str | None = None
    enabled: bool = True
    use_vertex_groups: bool = True
    use_bone_envelopes: bool = False
    use_deform_preserve_volume: bool = False
    vertex_group: str | None = None
    invert_vertex_group: bool = False


RiggingOperationRequest = (
    RiggingArmatureRequestVO
    | RiggingBoneCollectionRequestVO
    | RiggingPoseRequestVO
    | RiggingConstraintRequestVO
    | RiggingShapeKeyRequestVO
    | RiggingDeformationRequestVO
)

RiggingOperationResult = ArmatureStateVO | DeformationStateVO | RiggingMutationVO
