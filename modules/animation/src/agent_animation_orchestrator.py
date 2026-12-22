"""Animation agent orchestrator implementing IAnimationAggregate."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from uuid import uuid4

from modules.animation.src.contract_animation_aggregate import IAnimationAggregate
from modules.animation.src.contract_animation_protocol import (
    IAnimationActionLayerProtocol,
    IAnimationDriverProtocol,
    IAnimationEventEmitter,
    IAnimationFCurveEditProtocol,
    IAnimationImportLinkProtocol,
    IAnimationKeyframeProtocol,
    IAnimationKeyingSetProtocol,
    IAnimationPoseAssetProtocol,
    IAnimationStateProtocol,
    IAnimationTimelineProtocol,
    INlaBakeValidationProtocol,
    INlaLayerMaskProtocol,
    INlaTrackStripProtocol,
)
from modules.animation.src.taxonomy_animation_constant import DEFAULT_BAKED_ACTION_NAME
from modules.animation.src.taxonomy_animation_event import (
    AnimationKeyframeInsertedEvent,
    AnimationStateInspectedEvent,
    AnimationTimelineUpdatedEvent,
    NlaBakedEvent,
    NlaLayerUpdatedEvent,
    NlaUpdatedEvent,
)
from modules.animation.src.taxonomy_animation_vo import (
    AnimationActionLayerRequestVO,
    AnimationActionLinkRequestVO,
    AnimationActionLinkVO,
    AnimationActionVO,
    AnimationDriverRequestVO,
    AnimationFCurveEditRequestVO,
    AnimationImportRequestVO,
    AnimationImportVO,
    AnimationKeyframeRequestVO,
    AnimationKeyingSetRequestVO,
    AnimationMutationVO,
    AnimationOperationRequest,
    AnimationOperationResult,
    AnimationPoseAssetRequestVO,
    AnimationPoseAssetStateVO,
    AnimationPoseAssetVO,
    AnimationStateRequestVO,
    AnimationStateVO,
    AnimationTimelineRequestVO,
    NlaBakeVO,
    NlaLayerVO,
    NlaMaskVO,
    NlaMutationVO,
    NlaStripVO,
    NlaTrackVO,
    NlaValidationRequestVO,
    NlaValidationVO,
    ShapeKeyKeyframeVO,
)
from modules.shared.src.taxonomy_core_vo import ObjectName, RequestId, SuccessFlag

# A concrete request VO routed to its async handler.
_OperationHandler = Callable[[AnimationOperationRequest], Awaitable[AnimationOperationResult]]


# ─── Block 1: Module Declaration ───
class AnimationOrchestrator(IAnimationAggregate):
    """Coordinate animation subsystem protocols without owning gateway transport."""

    def __init__(
        self,
        state: IAnimationStateProtocol,
        keyframe: IAnimationKeyframeProtocol,
        timeline: IAnimationTimelineProtocol,
        nla_track_strip: INlaTrackStripProtocol,
        nla_layer_mask: INlaLayerMaskProtocol,
        nla_bake_validation: INlaBakeValidationProtocol,
        pose_asset: IAnimationPoseAssetProtocol,
        import_link: IAnimationImportLinkProtocol,
        driver: IAnimationDriverProtocol | None = None,
        keying_set: IAnimationKeyingSetProtocol | None = None,
        action_layer: IAnimationActionLayerProtocol | None = None,
        fcurve_edit: IAnimationFCurveEditProtocol | None = None,
        event_emitter: IAnimationEventEmitter | None = None,
    ) -> None:
        self._state = state
        self._keyframe = keyframe
        self._timeline = timeline
        self._nla_track_strip = nla_track_strip
        self._nla_layer_mask = nla_layer_mask
        self._nla_bake_validation = nla_bake_validation
        self._pose_asset = pose_asset
        self._import_link = import_link
        self._driver = driver
        self._keying_set = keying_set
        self._action_layer = action_layer
        self._fcurve_edit = fcurve_edit
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    # Static dispatch table: request VO type → handler method name.
    # Built once at class level, so `execute()` does not allocate per-call closures.
    _HANDLER_METHODS: dict[type[AnimationOperationRequest], str] = {
        AnimationStateRequestVO: "run_state",
        AnimationKeyframeRequestVO: "run_keyframe",
        AnimationTimelineRequestVO: "run_timeline",
        NlaValidationRequestVO: "run_validate",
        AnimationPoseAssetRequestVO: "run_pose",
        AnimationImportRequestVO: "run_import",
        AnimationActionLinkRequestVO: "run_link",
        AnimationDriverRequestVO: "run_driver",
        AnimationKeyingSetRequestVO: "run_keying_set",
        AnimationActionLayerRequestVO: "run_action_layer",
        AnimationFCurveEditRequestVO: "run_fcurve_edit",
    }

    async def execute(self, request: AnimationOperationRequest) -> AnimationOperationResult:
        """Dispatch an animation operation by request VO type."""
        method_name = self._HANDLER_METHODS.get(type(request))
        if method_name is None:
            raise ValueError(f"Unsupported animation request type: {type(request).__name__}")
        handler: _OperationHandler = getattr(self, method_name)
        return await handler(request)

    async def run_state(self, req: AnimationStateRequestVO) -> AnimationOperationResult:
        return await self.get_state(ObjectName(req.object_name), req.limit)

    async def run_keyframe(self, req: AnimationKeyframeRequestVO) -> AnimationOperationResult:
        return await self._dispatch_keyframe(req)

    async def run_timeline(self, req: AnimationTimelineRequestVO) -> AnimationOperationResult:
        return await self.set_timeline(req.frame_start, req.frame_end, req.current_frame)

    async def run_validate(self, req: NlaValidationRequestVO) -> AnimationOperationResult:
        return await self.validate_nla_assembly(req.armature_name, req.limit)

    async def run_pose(self, req: AnimationPoseAssetRequestVO) -> AnimationOperationResult:
        return await self.apply_pose_asset(req.armature_name, req.pose_name, req.blend_factor, req.flipped)

    async def run_import(self, req: AnimationImportRequestVO) -> AnimationOperationResult:
        return await self.import_animation_file(req.source_path, req.importer)

    async def run_link(self, req: AnimationActionLinkRequestVO) -> AnimationOperationResult:
        return await self.link_action_to_armature(req.armature_name, req.action_name)

    async def run_driver(self, req: AnimationDriverRequestVO) -> AnimationOperationResult:
        return await self._dispatch_driver(req)

    async def run_keying_set(self, req: AnimationKeyingSetRequestVO) -> AnimationOperationResult:
        return await self._dispatch_keying_set(req)

    async def run_action_layer(self, req: AnimationActionLayerRequestVO) -> AnimationOperationResult:
        return await self._dispatch_action_layer(req)

    async def run_fcurve_edit(self, req: AnimationFCurveEditRequestVO) -> AnimationOperationResult:
        return await self._dispatch_fcurve_edit(req)

    async def get_state(self, object_name: ObjectName | str, limit: int = 100) -> AnimationStateVO:
        result = await self._state.get_state(str(object_name), limit)
        await self._emit(
            AnimationStateInspectedEvent(
                correlation_id=RequestId(str(uuid4())),
                object_name=result.object_name,
                curve_count=len(result.curves),
                success=SuccessFlag(True),
            )
        )
        return result

    async def insert_keyframe(
        self, object_name: ObjectName | str, frame: int, data_path: str, index: int | None = None
    ) -> AnimationMutationVO:
        result = await self._keyframe.insert_keyframe(str(object_name), frame, data_path, index)
        await self._emit(
            AnimationKeyframeInsertedEvent(
                correlation_id=RequestId(str(uuid4())),
                object_name=result.object_name,
                data_path=result.data_path or data_path,
                frame=result.frame or frame,
                success=SuccessFlag(True),
            )
        )
        return result

    async def set_timeline(
        self, frame_start: int, frame_end: int, current_frame: int | None = None
    ) -> AnimationMutationVO:
        result = await self._timeline.set_timeline(frame_start, frame_end, current_frame)
        await self._emit(
            AnimationTimelineUpdatedEvent(
                correlation_id=RequestId(str(uuid4())),
                frame_start=result.frame_start if result.frame_start is not None else frame_start,
                frame_end=result.frame_end if result.frame_end is not None else frame_end,
                current_frame=(
                    result.current_frame
                    if result.current_frame is not None
                    else (frame_end if current_frame is None else current_frame)
                ),
                success=SuccessFlag(True),
            )
        )
        return result

    async def insert_pose_bone_keyframe(
        self,
        armature_name: str,
        bone_name: str,
        frame: int,
        data_path: str,
        index: int | None = None,
    ) -> AnimationMutationVO:
        return await self._keyframe.insert_pose_bone_keyframe(armature_name, bone_name, frame, data_path, index)

    async def list_keyframes(self, object_name: ObjectName | str, limit: int = 100) -> AnimationStateVO:
        return await self._state.list_keyframes(str(object_name), limit)

    async def list_actions(self, armature_name: str | None = None, limit: int = 100) -> tuple[AnimationActionVO, ...]:
        return await self._state.list_actions(armature_name, limit)

    async def import_animation_file(self, source_path: str, importer: str | None = None) -> AnimationImportVO:
        return await self._import_link.import_animation_file(source_path, importer)

    async def link_action_to_armature(self, armature_name: str, action_name: str) -> AnimationActionLinkVO:
        return await self._import_link.link_action_to_armature(armature_name, action_name)

    async def list_pose_assets(self, limit: int = 100) -> tuple[AnimationPoseAssetVO, ...]:
        return await self._pose_asset.list_pose_assets(limit)

    async def create_pose_asset(
        self, armature_name: str, pose_name: str, catalog_path: str | None = None
    ) -> AnimationPoseAssetVO:
        return await self._pose_asset.create_pose_asset(armature_name, pose_name, catalog_path)

    async def apply_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float = 1.0, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        return await self._pose_asset.apply_pose_asset(armature_name, asset_name, blend_factor, flipped)

    async def blend_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        return await self._pose_asset.blend_pose_asset(armature_name, asset_name, blend_factor, flipped)

    async def set_shape_key_keyframe(
        self, mesh_name: str, shape_key_name: str, value: float, frame: int
    ) -> ShapeKeyKeyframeVO:
        return await self._keyframe.set_shape_key_keyframe(mesh_name, shape_key_name, value, frame)

    async def create_nla_track(
        self, armature_name: str, track_name: str, is_solo: bool = False, is_muted: bool = False
    ) -> NlaTrackVO:
        result = await self._nla_track_strip.create_nla_track(armature_name, track_name, is_solo, is_muted)
        await self._emit(
            NlaUpdatedEvent(
                correlation_id=RequestId(str(uuid4())),
                armature_name=result.armature_name,
                track_name=result.track_name,
                strip_name=None,
                success=SuccessFlag(True),
            )
        )
        return result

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
        result = await self._nla_track_strip.add_nla_strip(
            armature_name,
            track_name,
            action_name,
            strip_name,
            frame_start,
            scale,
            repeat,
            blend_in,
            blend_out,
            influence,
            blend_type,
            extrapolation,
            reverse,
        )
        await self._emit(
            NlaUpdatedEvent(
                correlation_id=RequestId(str(uuid4())),
                armature_name=result.armature_name,
                track_name=result.track_name,
                strip_name=result.strip_name,
                success=SuccessFlag(True),
            )
        )
        return result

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
        return await self._nla_track_strip.set_nla_strip(
            armature_name,
            track_name,
            strip_name,
            frame_start,
            scale,
            repeat,
            blend_in,
            blend_out,
            influence,
            blend_type,
            extrapolation,
            reverse,
        )

    async def set_animation_layer(
        self,
        armature_name: str,
        track_name: str,
        blend_type: str | None = None,
        influence: float | None = None,
        is_solo: bool | None = None,
        is_muted: bool | None = None,
    ) -> NlaLayerVO:
        result = await self._nla_layer_mask.set_animation_layer(
            armature_name, track_name, blend_type, influence, is_solo, is_muted
        )
        await self._emit(
            NlaLayerUpdatedEvent(
                correlation_id=RequestId(str(uuid4())),
                armature_name=result.armature_name,
                track_name=result.track_name,
                success=SuccessFlag(True),
            )
        )
        return result

    async def set_animation_mask(
        self, armature_name: str, track_name: str, strip_name: str, bone_names: list[str]
    ) -> NlaMaskVO:
        result = await self._nla_layer_mask.set_animation_mask(armature_name, track_name, strip_name, bone_names)
        await self._emit(
            NlaLayerUpdatedEvent(
                correlation_id=RequestId(str(uuid4())),
                armature_name=result.armature_name,
                track_name=result.track_name,
                success=SuccessFlag(True),
            )
        )
        return result

    async def remove_nla_strip(self, armature_name: str, track_name: str, strip_name: str) -> NlaMutationVO:
        return await self._nla_track_strip.remove_nla_strip(armature_name, track_name, strip_name)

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
        result = await self._nla_bake_validation.bake_nla_assembly(
            armature_name, frame_start, frame_end, step, output_action, clear_constraints, clear_nla
        )
        await self._emit(
            NlaBakedEvent(
                correlation_id=RequestId(str(uuid4())),
                armature_name=result.armature_name,
                output_action=result.output_action,
                success=SuccessFlag(True),
            )
        )
        return result

    async def validate_nla_assembly(self, armature_name: str, limit: int = 100) -> NlaValidationVO:
        return await self._nla_bake_validation.validate_nla_assembly(armature_name, limit)

    # ─── Block 3: Module Helpers ───
    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None:
            await self._event_emitter.emit(event)

    async def _dispatch_keyframe(self, request: AnimationKeyframeRequestVO) -> AnimationMutationVO | ShapeKeyKeyframeVO:
        if request.shape_key_name is not None:
            return await self.set_shape_key_keyframe(
                request.object_name,
                request.shape_key_name,
                0.0 if request.value is None else request.value,
                request.frame,
            )
        if request.armature_name is not None and request.bone_name is not None:
            return await self.insert_pose_bone_keyframe(
                request.armature_name, request.bone_name, request.frame, request.data_path, request.index
            )
        return await self.insert_keyframe(request.object_name, request.frame, request.data_path, request.index)

    async def _dispatch_driver(self, request: AnimationDriverRequestVO) -> AnimationOperationResult:
        if self._driver is None:
            raise ValueError("Driver capability is not wired into the animation orchestrator")
        if request.operation == "copy":
            return await self._driver.copy_driver(request.object_name, request.source_data_path, request.data_path)
        if request.operation == "remove":
            return await self._driver.remove_driver(request.object_name, request.data_path)
        return await self._driver.add_driver(
            request.object_name,
            request.data_path,
            request.driver_variable,
            request.target_object,
            request.target_property,
        )

    async def _dispatch_keying_set(self, request: AnimationKeyingSetRequestVO) -> AnimationOperationResult:
        if self._keying_set is None:
            raise ValueError("Keying set capability is not wired into the animation orchestrator")
        if request.operation == "add_path":
            return await self._keying_set.add_keying_set_path(
                request.armature_name, request.keying_set_name, request.path
            )
        if request.operation == "remove":
            return await self._keying_set.remove_keying_set(request.armature_name, request.keying_set_name)
        if request.operation == "export":
            return await self._keying_set.export_keying_set(
                request.armature_name, request.keying_set_name, request.export_path
            )
        return await self._keying_set.create_keying_set(request.armature_name, request.keying_set_name)

    async def _dispatch_action_layer(self, request: AnimationActionLayerRequestVO) -> AnimationOperationResult:
        if self._action_layer is None:
            raise ValueError("Action layer capability is not wired into the animation orchestrator")
        if request.operation == "stash":
            return await self._action_layer.stash_action(request.action_name, request.new_action_name)
        if request.operation == "create_slot":
            return await self._action_layer.create_action_slot(request.action_name, request.slot_id)
        if request.operation == "move_slot":
            return await self._action_layer.move_slot_channels(
                request.action_name, request.slot_id, request.target_action_name
            )
        return await self._action_layer.create_action_layer(request.action_name, request.layer_name)

    async def _dispatch_fcurve_edit(self, request: AnimationFCurveEditRequestVO) -> AnimationOperationResult:
        if self._fcurve_edit is None:
            raise ValueError("F-curve edit capability is not wired into the animation orchestrator")
        curves = list(request.curve_names)
        if request.operation == "decimate":
            return await self._fcurve_edit.decimate_curves(request.action_name, curves, request.factor)
        if request.operation == "easing":
            return await self._fcurve_edit.set_curve_easing(request.action_name, curves, request.easing_type)
        if request.operation == "interpolation":
            return await self._fcurve_edit.set_curve_interpolation(
                request.action_name, curves, request.interpolation_type
            )
        if request.operation == "convert":
            return await self._fcurve_edit.convert_samples(request.action_name, curves, request.to_samples)
        return await self._fcurve_edit.smooth_curves(request.action_name, curves, request.factor, request.iterations)
