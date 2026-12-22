"""Animation domain contract: 12 subsystem protocol interfaces (ABCs).

Subsystem protocols (FR-Animation-001..012):
- IAnimationStateProtocol (FR-Animation-001: Animation State)
- IAnimationKeyframeProtocol (FR-Animation-002: Keyframe Insertion)
- IAnimationTimelineProtocol (FR-Animation-003: Timeline)
- INlaTrackStripProtocol (FR-Animation-004: NLA Track & Strip)
- INlaLayerMaskProtocol (FR-Animation-005: NLA Layer & Mask)
- INlaBakeValidationProtocol (FR-Animation-006: NLA Bake & Validation)
- IAnimationPoseAssetProtocol (FR-Animation-007: Pose Asset)
- IAnimationImportLinkProtocol (FR-Animation-008: Animation Import & Link)
- IAnimationDriverProtocol (FR-Animation-009: Driver)
- IAnimationKeyingSetProtocol (FR-Animation-010: Keying Set)
- IAnimationActionLayerProtocol (FR-Animation-011: Action Layer & Slot)
- IAnimationFCurveEditProtocol (FR-Animation-012: F-Curve Editing)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any, Protocol, runtime_checkable

from .taxonomy_animation_constant import DEFAULT_BAKED_ACTION_NAME
from .taxonomy_animation_vo import (
    AnimationActionLinkVO,
    AnimationActionVO,
    AnimationImportVO,
    AnimationMutationVO,
    AnimationPoseAssetStateVO,
    AnimationPoseAssetVO,
    AnimationStateVO,
    NlaBakeVO,
    NlaLayerVO,
    NlaMaskVO,
    NlaMutationVO,
    NlaStripVO,
    NlaTrackVO,
    NlaValidationVO,
    ShapeKeyKeyframeVO,
)


@runtime_checkable
class IBlenderCodeGateway(Protocol):
    """Duck-typed gateway: execute Blender Python code and return a Mapping result."""

    async def execute_blender_code(self, code: str) -> Mapping[str, Any]:
        """Execute Blender Python code and return a Mapping result."""
        ...


@runtime_checkable
class IAnimationEventEmitter(Protocol):
    """Duck-typed event emitter used by AnimationOrchestrator."""

    async def emit(self, event: object) -> None:
        """Emit an animation domain event."""
        ...


class IAnimationStateProtocol(ABC):
    """FR-Animation-001: Inspect animation state, keyframe curves, and actions."""

    @abstractmethod
    async def get_state(self, object_name: str, limit: int = 100) -> AnimationStateVO:
        """Inspect animation state and F-curves for an object."""
        ...

    @abstractmethod
    async def list_actions(self, armature_name: str | None = None, limit: int = 100) -> tuple[AnimationActionVO, ...]:
        """List actions in the scene, optionally filtered by armature."""
        ...

    @abstractmethod
    async def list_keyframes(self, object_name: str, limit: int = 100) -> AnimationStateVO:
        """List bounded keyframes for an object."""
        ...


class IAnimationKeyframeProtocol(ABC):
    """FR-Animation-002: Insert object, pose-bone, and shape-key keyframes."""

    @abstractmethod
    async def insert_keyframe(
        self, object_name: str, frame: int, data_path: str, index: int | None = None
    ) -> AnimationMutationVO:
        """Insert a keyframe on an object property."""
        ...

    @abstractmethod
    async def insert_pose_bone_keyframe(
        self,
        armature_name: str,
        bone_name: str,
        frame: int,
        data_path: str,
        index: int | None = None,
    ) -> AnimationMutationVO:
        """Insert a keyframe on a pose bone property."""
        ...

    @abstractmethod
    async def set_shape_key_keyframe(
        self, mesh_name: str, shape_key_name: str, value: float, frame: int
    ) -> ShapeKeyKeyframeVO:
        """Set and keyframe a mesh shape key value."""
        ...


class IAnimationTimelineProtocol(ABC):
    """FR-Animation-003: Configure scene timeline frame range and playback position."""

    @abstractmethod
    async def set_timeline(
        self, frame_start: int, frame_end: int, current_frame: int | None = None
    ) -> AnimationMutationVO:
        """Set scene frame_start, frame_end, and optional current_frame."""
        ...


class INlaTrackStripProtocol(ABC):
    """FR-Animation-004: Create, configure, and remove NLA tracks and strips."""

    @abstractmethod
    async def create_nla_track(
        self, armature_name: str, track_name: str, is_solo: bool = False, is_muted: bool = False
    ) -> NlaTrackVO:
        """Create or update an NLA track on an armature."""
        ...

    @abstractmethod
    async def add_nla_strip(
        self,
        armature_name: str,
        track_name: str,
        action_name: str,
        strip_name: str,
        frame_start: float,
        scale: float = 1.0,
        repeat: float = 1.0,
        blend_in: float = 0.0,
        blend_out: float = 0.0,
        influence: float = 1.0,
        blend_type: str = "REPLACE",
        extrapolation: str = "HOLD",
        reverse: bool = False,
    ) -> NlaStripVO:
        """Add an NLA strip from an action onto an NLA track."""
        ...

    @abstractmethod
    async def set_nla_strip(
        self,
        armature_name: str,
        track_name: str,
        strip_name: str,
        frame_start: float | None = None,
        scale: float | None = None,
        repeat: float | None = None,
        blend_in: float | None = None,
        blend_out: float | None = None,
        influence: float | None = None,
        blend_type: str | None = None,
        extrapolation: str | None = None,
        reverse: bool | None = None,
    ) -> NlaStripVO:
        """Update properties on an existing NLA strip."""
        ...

    @abstractmethod
    async def remove_nla_strip(self, armature_name: str, track_name: str, strip_name: str) -> NlaMutationVO:
        """Remove an NLA strip from an NLA track."""
        ...


class INlaLayerMaskProtocol(ABC):
    """FR-Animation-005: Configure NLA animation layers and per-strip bone masks."""

    @abstractmethod
    async def set_animation_layer(
        self,
        armature_name: str,
        track_name: str,
        blend_type: str | None = None,
        influence: float | None = None,
        is_solo: bool | None = None,
        is_muted: bool | None = None,
    ) -> NlaLayerVO:
        """Configure NLA layer blend, influence, solo, or mute settings."""
        ...

    @abstractmethod
    async def set_animation_mask(
        self, armature_name: str, track_name: str, strip_name: str, bone_names: list[str]
    ) -> NlaMaskVO:
        """Configure bone mask on an NLA strip."""
        ...


class INlaBakeValidationProtocol(ABC):
    """FR-Animation-006: Bake NLA assemblies and validate assembly consistency."""

    @abstractmethod
    async def bake_nla_assembly(
        self,
        armature_name: str,
        frame_start: int,
        frame_end: int,
        step: int = 1,
        output_action: str = DEFAULT_BAKED_ACTION_NAME,
        clear_constraints: bool = False,
        clear_nla: bool = False,
    ) -> NlaBakeVO:
        """Bake an NLA assembly into a single action."""
        ...

    @abstractmethod
    async def validate_nla_assembly(self, armature_name: str, limit: int = 100) -> NlaValidationVO:
        """Validate an armature's NLA tracks and strips."""
        ...


class IAnimationPoseAssetProtocol(ABC):
    """FR-Animation-007: Create, list, apply, and blend pose-library assets."""

    @abstractmethod
    async def list_pose_assets(self, limit: int = 100) -> tuple[AnimationPoseAssetVO, ...]:
        """List pose assets in the scene."""
        ...

    @abstractmethod
    async def create_pose_asset(
        self, armature_name: str, pose_name: str, catalog_path: str | None = None
    ) -> AnimationPoseAssetVO:
        """Create a pose asset from an armature pose."""
        ...

    @abstractmethod
    async def apply_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float = 1.0, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        """Apply a pose asset to an armature."""
        ...

    @abstractmethod
    async def blend_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        """Blend a pose asset onto an armature."""
        ...


class IAnimationImportLinkProtocol(ABC):
    """FR-Animation-008: Import animation files and link actions to armatures."""

    @abstractmethod
    async def import_animation_file(self, source_path: str, importer: str | None = None) -> AnimationImportVO:
        """Import an animation file into Blender."""
        ...

    @abstractmethod
    async def link_action_to_armature(self, armature_name: str, action_name: str) -> AnimationActionLinkVO:
        """Link an existing action to an armature object."""
        ...


class IAnimationDriverProtocol(ABC):
    """FR-Animation-009: Add, copy, and remove F-curve drivers."""

    @abstractmethod
    async def add_driver(
        self,
        object_name: str,
        data_path: str,
        driver_variable: str,
        target_object: str,
        target_property: str,
    ) -> AnimationMutationVO:
        """Add a driver to an object property channel."""
        ...

    @abstractmethod
    async def copy_driver(self, object_name: str, source_data_path: str, target_data_path: str) -> AnimationMutationVO:
        """Copy a driver from source data path to target data path."""
        ...

    @abstractmethod
    async def remove_driver(self, object_name: str, data_path: str) -> AnimationMutationVO:
        """Remove a driver from an object property channel."""
        ...


class IAnimationKeyingSetProtocol(ABC):
    """FR-Animation-010: Create, populate, remove, and export keying sets."""

    @abstractmethod
    async def create_keying_set(self, armature_name: str, keying_set_name: str) -> AnimationMutationVO:
        """Create a keying set on an armature."""
        ...

    @abstractmethod
    async def add_keying_set_path(self, armature_name: str, keying_set_name: str, path: str) -> AnimationMutationVO:
        """Add a property path to an existing keying set."""
        ...

    @abstractmethod
    async def remove_keying_set(self, armature_name: str, keying_set_name: str) -> AnimationMutationVO:
        """Remove a keying set from an armature."""
        ...

    @abstractmethod
    async def export_keying_set(
        self, armature_name: str, keying_set_name: str, export_path: str
    ) -> AnimationMutationVO:
        """Export a keying set to disk."""
        ...


class IAnimationActionLayerProtocol(ABC):
    """FR-Animation-011: Manage action layers, stashing, and action slots."""

    @abstractmethod
    async def create_action_layer(self, action_name: str, layer_name: str) -> AnimationMutationVO:
        """Create a layer on an action."""
        ...

    @abstractmethod
    async def stash_action(self, action_name: str, new_action_name: str) -> AnimationMutationVO:
        """Stash an action into a duplicate copy."""
        ...

    @abstractmethod
    async def create_action_slot(self, action_name: str, slot_id: str) -> AnimationMutationVO:
        """Create an action slot for an ID data block."""
        ...

    @abstractmethod
    async def move_slot_channels(self, action_name: str, slot_id: str, target_action_name: str) -> AnimationMutationVO:
        """Move slot channels to another action."""
        ...


class IAnimationFCurveEditProtocol(ABC):
    """FR-Animation-012: Smooth, decimate, ease, interpolate, and convert F-curves."""

    @abstractmethod
    async def smooth_curves(
        self, action_name: str, curve_names: list[str], factor: float = 0.5, iterations: int = 1
    ) -> AnimationMutationVO:
        """Smooth F-curves in an action."""
        ...

    @abstractmethod
    async def decimate_curves(
        self, action_name: str, curve_names: list[str], factor: float = 0.5
    ) -> AnimationMutationVO:
        """Decimate F-curves in an action."""
        ...

    @abstractmethod
    async def set_curve_easing(self, action_name: str, curve_names: list[str], easing_type: str) -> AnimationMutationVO:
        """Set F-curve easing mode."""
        ...

    @abstractmethod
    async def set_curve_interpolation(
        self, action_name: str, curve_names: list[str], interpolation_type: str
    ) -> AnimationMutationVO:
        """Set F-curve interpolation mode."""
        ...

    @abstractmethod
    async def convert_samples(
        self, action_name: str, curve_names: list[str], to_samples: bool = True
    ) -> AnimationMutationVO:
        """Convert F-curves between keyframes and samples."""
        ...
