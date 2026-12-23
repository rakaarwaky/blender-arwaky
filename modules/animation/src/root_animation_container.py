"""Composition root for the Animation AES feature."""

from __future__ import annotations

from modules.animation.src.agent_animation_orchestrator import AnimationOrchestrator
from modules.animation.src.capabilities_animation_action_layer_executor import AnimationActionLayerExecutor
from modules.animation.src.capabilities_animation_driver_executor import AnimationDriverExecutor
from modules.animation.src.capabilities_animation_executor import AnimationExecutor
from modules.animation.src.capabilities_animation_fcurve_executor import AnimationFCurveExecutor
from modules.animation.src.capabilities_animation_import_executor import AnimationImportExecutor
from modules.animation.src.capabilities_animation_keyframe_executor import AnimationKeyframeExecutor
from modules.animation.src.capabilities_animation_keying_set_executor import AnimationKeyingSetExecutor
from modules.animation.src.capabilities_animation_nla_bake_executor import AnimationNlaBakeExecutor
from modules.animation.src.capabilities_animation_nla_executor import AnimationNlaExecutor
from modules.animation.src.capabilities_animation_nla_layer_executor import AnimationNlaLayerExecutor
from modules.animation.src.capabilities_animation_pose_executor import AnimationPoseExecutor
from modules.animation.src.capabilities_animation_timeline_executor import AnimationTimelineExecutor
from modules.animation.src.contract_animation_protocol import IAnimationEventEmitter, IBlenderCodeGateway


class AnimationContainer:
    """Wire the injected gateway executor to the Animation agent."""

    def __init__(self, code_executor: IBlenderCodeGateway, event_emitter: IAnimationEventEmitter | None = None) -> None:
        self._orchestrator = AnimationOrchestrator(
            state=AnimationExecutor(code_executor),
            keyframe=AnimationKeyframeExecutor(code_executor),
            timeline=AnimationTimelineExecutor(code_executor),
            nla_track_strip=AnimationNlaExecutor(code_executor),
            nla_layer_mask=AnimationNlaLayerExecutor(code_executor),
            nla_bake_validation=AnimationNlaBakeExecutor(code_executor),
            pose_asset=AnimationPoseExecutor(code_executor),
            import_link=AnimationImportExecutor(code_executor),
            driver=AnimationDriverExecutor(code_executor),
            keying_set=AnimationKeyingSetExecutor(code_executor),
            action_layer=AnimationActionLayerExecutor(code_executor),
            fcurve_edit=AnimationFCurveExecutor(code_executor),
            event_emitter=event_emitter,
        )

    @property
    def aggregate(self) -> AnimationOrchestrator:
        return self._orchestrator


def create_animation_feature(
    code_executor: IBlenderCodeGateway, event_emitter: IAnimationEventEmitter | None = None
) -> AnimationOrchestrator:
    """Create the fully wired Animation feature aggregate."""
    return AnimationContainer(code_executor, event_emitter=event_emitter).aggregate
