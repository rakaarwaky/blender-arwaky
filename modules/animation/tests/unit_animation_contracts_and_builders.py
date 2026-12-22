from __future__ import annotations

import pytest

from modules.animation.src.contract_animation_aggregate import IAnimationAggregate
from modules.animation.src.root_animation_container import create_animation_feature
from modules.animation.src.taxonomy_animation_error import (
    AnimationError,
    AnimationErrorCategory,
    AnimationErrorDetails,
)
from modules.animation.src.taxonomy_animation_event import (
    AnimationKeyframeInsertedEvent,
    AnimationStateInspectedEvent,
)
from modules.animation.src.taxonomy_animation_vo import (
    AnimationActionLayerRequestVO,
    AnimationDriverRequestVO,
    AnimationFCurveEditRequestVO,
    AnimationKeyframeRequestVO,
    AnimationKeyingSetRequestVO,
    AnimationMutationVO,
    AnimationStateRequestVO,
    AnimationTimelineRequestVO,
    NlaValidationRequestVO,
)
from modules.animation.src.utility_animation_code_builder import (
    build_add_nla_strip_code,
    build_bake_nla_assembly_code,
    build_create_nla_track_code,
    build_get_state_code,
    build_insert_keyframe_code,
    build_set_timeline_code,
    build_validate_nla_assembly_code,
)
from modules.shared.src.taxonomy_core_vo import Prompt, RequestId, SuccessFlag


class _FakeGateway:
    def __init__(self, result: object) -> None:
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str) -> object:
        self.codes.append(code)
        return self.result


def test_code_builders_escape_names_and_emit_expected_bpy_calls() -> None:
    state_code = build_get_state_code('Cube"A', 25)
    assert '"Cube\\"A"' in state_code
    assert "[:25]" in state_code

    kf_code = build_insert_keyframe_code("Cube", 12, "location", 0)
    assert "frame_set(12)" in kf_code
    assert 'data_path="location", index=0' in kf_code

    tl_code = build_set_timeline_code(1, 120, 24)
    assert "scene.frame_start = 1" in tl_code
    assert "scene.frame_end = 120" in tl_code
    assert "scene.frame_set(24)" in tl_code

    track_code = build_create_nla_track_code("Rig", "WalkTrack", True, False)
    assert "track.is_solo = True" in track_code

    strip_code = build_add_nla_strip_code(
        "Rig", "WalkTrack", "WalkAction", "WalkStrip", 1, 1.0, 2.0, 4.0, 4.0, 0.8, "REPLACE", "HOLD", False
    )
    assert 'track.strips.new("WalkStrip", 1, action)' in strip_code

    bake_code = build_bake_nla_assembly_code("Rig", 1, 60, 2, "BakedAction", True, False)
    assert "bpy.ops.nla.bake(" in bake_code
    assert "step=2" in bake_code

    val_code = build_validate_nla_assembly_code("Rig", 50)
    assert "[:50]" in val_code

    for snippet in (state_code, kf_code, tl_code, track_code, strip_code, bake_code, val_code):
        compile(snippet, "generated", "exec")


def test_taxonomy_error_and_event_construction() -> None:
    err = AnimationError(
        category=AnimationErrorCategory.VALIDATION,
        message=Prompt("Bad frame"),
        details=AnimationErrorDetails((Prompt("frame=999999"),)),
    )
    assert "Bad frame" in str(err)
    assert err.category is AnimationErrorCategory.VALIDATION
    assert "Bad frame" in str(err.to_prompt())

    from modules.animation.src.taxonomy_animation_event import AnimationFailedEvent

    failed = AnimationFailedEvent(
        correlation_id=RequestId("req-fail"),
        error_category=AnimationErrorCategory.GATEWAY,
        message=Prompt("Gateway failed"),
    )
    assert failed.error_category is AnimationErrorCategory.GATEWAY
    assert failed.success == SuccessFlag(False)

    ev1 = AnimationStateInspectedEvent(
        correlation_id=RequestId("req-1"), object_name="Cube", curve_count=3, success=SuccessFlag(True)
    )
    ev2 = AnimationKeyframeInsertedEvent(
        correlation_id=RequestId("req-2"), object_name="Cube", data_path="location", frame=10, success=SuccessFlag(True)
    )
    assert ev1.curve_count == 3
    assert ev2.frame == 10


@pytest.mark.asyncio
async def test_orchestrator_execute_dispatches_core_requests() -> None:
    gateway = _FakeGateway(
        {
            "object_name": "Cube",
            "action_name": "Idle",
            "frame_start": 1,
            "frame_end": 100,
            "current_frame": 10,
            "curves": [],
        }
    )
    feature = create_animation_feature(gateway)
    assert isinstance(feature, IAnimationAggregate)

    state = await feature.execute(AnimationStateRequestVO(object_name="Cube", limit=10))
    assert state.object_name == "Cube"
    assert state.action_name == "Idle"
    assert '"Cube"' in gateway.codes[0]

    gateway.result = {"object_name": "Cube", "data_path": "location", "frame": 5, "changed": True}
    kf = await feature.execute(AnimationKeyframeRequestVO(object_name="Cube", frame=5, data_path="location"))
    assert kf.frame == 5
    assert "frame_set(5)" in gateway.codes[1]

    gateway.result = {"frame_start": 1, "frame_end": 50, "current_frame": 25}
    tl = await feature.execute(AnimationTimelineRequestVO(frame_start=1, frame_end=50, current_frame=25))
    assert tl.frame_end == 50
    assert "scene.frame_start = 1" in gateway.codes[2]

    gateway.result = {
        "armature_name": "Rig",
        "track_count": 1,
        "strip_count": 1,
        "frame_start": 1.0,
        "frame_end": 50.0,
        "approved": True,
        "warnings": [],
    }
    val = await feature.execute(NlaValidationRequestVO(armature_name="Rig", limit=10))
    assert val.approved is True


@pytest.mark.asyncio
async def test_orchestrator_execute_wired_part_b_dispatches() -> None:
    gateway = _FakeGateway({"object_name": "Cube", "data_path": "location", "changed": True})
    feature = create_animation_feature(gateway)

    result = await feature.execute(AnimationDriverRequestVO(object_name="Cube", data_path="location"))
    assert isinstance(result, AnimationMutationVO)
    assert result.object_name == "Cube"

    gateway.result = {"object_name": "Rig", "data_path": "keying_sets", "changed": True}
    result = await feature.execute(AnimationKeyingSetRequestVO(armature_name="Rig", keying_set_name="KS"))
    assert isinstance(result, AnimationMutationVO)
    assert result.object_name == "Rig"

    gateway.result = {"object_name": "Act", "data_path": "layers", "changed": True}
    result = await feature.execute(AnimationActionLayerRequestVO(action_name="Act", layer_name="L1"))
    assert isinstance(result, AnimationMutationVO)
    assert result.object_name == "Act"

    gateway.result = {"object_name": "Act", "data_path": "fcurves", "changed": True}
    result = await feature.execute(AnimationFCurveEditRequestVO(action_name="Act"))
    assert isinstance(result, AnimationMutationVO)
    assert result.object_name == "Act"


def test_list_actions_builder_includes_nla_strip_actions_and_bake_restores_mode() -> None:
    from modules.animation.src.utility_animation_code_builder import (
        build_apply_pose_asset_code,
        build_create_pose_asset_code,
        build_import_animation_code,
        build_link_action_code,
        build_list_actions_code,
        build_list_pose_assets_code,
    )

    actions_code = build_list_actions_code("Rig", 25)
    assert "nla_tracks" in actions_code
    assert "strip.action" in actions_code

    bake_code = build_bake_nla_assembly_code("Rig", 1, 24, 1, "Baked_NLA_Assembly", False, False)
    assert "prior_mode" in bake_code
    assert "prior_selection" in bake_code

    assert "asset_data" in build_list_pose_assets_code(10)
    assert "create_pose_asset" in build_create_pose_asset_code("Rig", "Idle", "Locomotion")
    assert "blend_pose_asset" in build_apply_pose_asset_code("Rig", "Idle", 0.5, False, True)
    assert "import_scene.fbx" in build_import_animation_code("/tmp/walk.fbx", "fbx")
    assert "animation_data.action = action" in build_link_action_code("Rig", "Walk")

    all_actions_code = build_list_actions_code(None, 5)
    assert "[:5]" in all_actions_code
    for snippet in (
        actions_code,
        all_actions_code,
        bake_code,
        build_list_pose_assets_code(10),
        build_create_pose_asset_code("Rig", "Idle", "Locomotion"),
        build_apply_pose_asset_code("Rig", "Idle", 0.5, False, True),
        build_import_animation_code("/tmp/walk.fbx", "fbx"),
        build_link_action_code("Rig", "Walk"),
    ):
        compile(snippet, "generated", "exec")
