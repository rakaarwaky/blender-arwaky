from __future__ import annotations

import pytest

from modules.animation.src.root_animation_container import create_animation_feature


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str):
        self.codes.append(code)
        return self.result


@pytest.mark.asyncio
async def test_animation_state_returns_curves_and_keyframes() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Cube",
            "action_name": "CubeAction",
            "frame_start": 1,
            "frame_end": 120,
            "current_frame": 24,
            "curves": [
                {
                    "data_path": "location",
                    "array_index": 0,
                    "keyframes": [{"frame": 1, "value": 0, "index": 0}],
                }
            ],
        }
    )

    result = await create_animation_feature(gateway).get_state("Cube")

    _require(result.action_name == "CubeAction", "test assertion failed")
    _require(result.curves[0].keyframes[0].frame == 1, "test assertion failed")
    _require('"Cube"' in gateway.codes[0], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_rejects_unsupported_path_before_gateway() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="Unsupported animation data path"):
        await create_animation_feature(gateway).insert_keyframe("Cube", 1, "location.x")

    _require(gateway.codes == [], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_timeline_rejects_out_of_range_current_frame() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="within the timeline range"):
        await create_animation_feature(gateway).set_timeline(1, 10, 20)


@pytest.mark.asyncio
async def test_animation_keyframe_returns_typed_mutation() -> None:
    gateway = FakeGateway({"object_name": "Cube", "data_path": "scale", "frame": 12, "changed": True})

    result = await create_animation_feature(gateway).insert_keyframe("Cube", 12, "scale")

    _require(result.object_name == "Cube", "test assertion failed")
    _require(result.data_path == "scale", "test assertion failed")
    _require(result.frame == 12, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_lists_actions_with_typed_result() -> None:
    gateway = FakeGateway(
        {"actions": [{"name": "Walk", "frame_start": 1, "frame_end": 48, "curve_count": 6, "slot_count": 1}]}
    )

    result = await create_animation_feature(gateway).list_actions("Rig")

    _require(result[0].name == "Walk", "test assertion failed")
    _require(result[0].curve_count == 6, "test assertion failed")
    _require('"Rig"' in gateway.codes[0], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_import_rejects_unsupported_format_before_gateway(tmp_path) -> None:
    gateway = FakeGateway({})
    source_path = tmp_path / "animation.glb"

    with pytest.raises(ValueError, match="importer must be fbx or bvh"):
        await create_animation_feature(gateway).import_animation_file(str(source_path))

    _require(gateway.codes == [], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_import_returns_created_actions(tmp_path) -> None:
    gateway = FakeGateway(
        {
            "source_path": str(tmp_path / "walk.bvh"),
            "importer": "bvh",
            "imported_objects": ["mocap"],
            "action_names": ["Walk"],
            "warnings": [],
        }
    )

    result = await create_animation_feature(gateway).import_animation_file(str(tmp_path / "walk.bvh"))

    _require(result.importer == "bvh", "test assertion failed")
    _require(result.action_names == ("Walk",), "test assertion failed")


@pytest.mark.asyncio
async def test_animation_links_action_to_armature() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "action_name": "Walk",
            "previous_action_name": "Idle",
            "changed": True,
        }
    )

    result = await create_animation_feature(gateway).link_action_to_armature("Rigify", "Walk")

    _require(result.action_name == "Walk", "test assertion failed")
    _require(result.previous_action_name == "Idle", "test assertion failed")
    _require(result.changed is True, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_lists_pose_assets_with_typed_result() -> None:
    gateway = FakeGateway({"assets": [{"name": "T-Pose", "is_pose_asset": True, "frame_start": 1, "frame_end": 1}]})

    result = await create_animation_feature(gateway).list_pose_assets()

    _require(result[0].name == "T-Pose", "test assertion failed")
    _require(result[0].is_pose_asset is True, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_applies_flipped_pose_asset() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "asset_name": "T-Pose",
            "blend_factor": 1.0,
            "flipped": True,
            "changed": True,
        }
    )

    result = await create_animation_feature(gateway).apply_pose_asset("Rigify", "T-Pose", flipped=True)

    _require(result.flipped is True, "test assertion failed")
    _require(result.asset_name == "T-Pose", "test assertion failed")


@pytest.mark.asyncio
async def test_animation_rejects_pose_blend_outside_bounds() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="blend_factor"):
        await create_animation_feature(gateway).apply_pose_asset("Rigify", "T-Pose", blend_factor=1.1)

    _require(gateway.codes == [], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_sets_shape_key_keyframe() -> None:
    gateway = FakeGateway({"mesh_name": "Body", "shape_key_name": "Smile", "value": 0.8, "frame": 12, "changed": True})

    result = await create_animation_feature(gateway).set_shape_key_keyframe("Body", "Smile", 0.8, 12)

    _require(result.shape_key_name == "Smile", "test assertion failed")
    _require(result.value == 0.8, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_rejects_shape_key_value_outside_bounds() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="value must be between"):
        await create_animation_feature(gateway).set_shape_key_keyframe("Body", "Smile", 1.2, 1)

    _require(gateway.codes == [], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_creates_nla_track() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "track_name": "Base",
            "strip_count": 0,
            "is_solo": False,
            "is_muted": False,
            "changed": True,
        }
    )
    result = await create_animation_feature(gateway).create_nla_track("Rigify", "Base")
    _require(result.track_name == "Base", "test assertion failed")
    _require(result.changed is True, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_adds_nla_strip() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "track_name": "Base",
            "strip_name": "Walk",
            "action_name": "Walk",
            "frame_start": 1.0,
            "frame_end": 25.0,
            "scale": 1.0,
            "repeat": 1.0,
            "blend_in": 2.0,
            "blend_out": 2.0,
            "influence": 1.0,
            "blend_type": "REPLACE",
            "extrapolation": "HOLD",
            "reversed": False,
            "changed": True,
        }
    )
    result = await create_animation_feature(gateway).add_nla_strip(
        "Rigify", "Base", "Walk", "Walk", 1, blend_in=2, blend_out=2
    )
    _require(result.action_name == "Walk", "test assertion failed")
    _require(result.blend_in == 2.0, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_updates_nla_strip() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "track_name": "Base",
            "strip_name": "Walk",
            "action_name": "Walk",
            "frame_start": 5.0,
            "frame_end": 29.0,
            "scale": 1.0,
            "repeat": 1.0,
            "blend_in": 2.0,
            "blend_out": 2.0,
            "influence": 0.75,
            "blend_type": "ADD",
            "extrapolation": "HOLD",
            "reversed": False,
            "changed": True,
        }
    )
    result = await create_animation_feature(gateway).set_nla_strip(
        "Rigify", "Base", "Walk", frame_start=5, influence=0.75, blend_type="ADD"
    )
    _require(result.influence == 0.75, "test assertion failed")
    _require(result.blend_type == "ADD", "test assertion failed")


@pytest.mark.asyncio
async def test_animation_sets_nla_layer() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "track_name": "UpperBody",
            "blend_type": "ADD",
            "influence": 0.5,
            "is_solo": False,
            "is_muted": False,
            "changed": True,
        }
    )
    result = await create_animation_feature(gateway).set_animation_layer("Rigify", "UpperBody", "ADD", 0.5)
    _require(result.blend_type == "ADD", "test assertion failed")
    _require(result.influence == 0.5, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_sets_rigify_nla_mask() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "track_name": "UpperBody",
            "strip_name": "Gesture",
            "bone_names": ["hand_ik.L", "hand_ik.R"],
            "changed": True,
        }
    )
    result = await create_animation_feature(gateway).set_animation_mask(
        "Rigify", "UpperBody", "Gesture", ["hand_ik.L", "hand_ik.R"]
    )
    _require(result.bone_names == ("hand_ik.L", "hand_ik.R"), "test assertion failed")


@pytest.mark.asyncio
async def test_animation_rejects_deform_nla_mask() -> None:
    gateway = FakeGateway({})
    with pytest.raises(ValueError, match="animator controls"):
        await create_animation_feature(gateway).set_animation_mask("Rigify", "Base", "Walk", ["DEF-upper_arm.L"])
    _require(gateway.codes == [], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_bakes_nla_assembly() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "output_action": "Final",
            "frame_start": 1,
            "frame_end": 24,
            "step": 1,
            "keyframe_count": 288,
            "cleared_constraints": False,
            "cleared_nla": True,
            "changed": True,
        }
    )
    result = await create_animation_feature(gateway).bake_nla_assembly(
        "Rigify", 1, 24, output_action="Final", clear_nla=True
    )
    _require(result.output_action == "Final", "test assertion failed")
    _require(result.cleared_nla is True, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_validates_nla_assembly() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Rigify",
            "track_count": 2,
            "strip_count": 3,
            "frame_start": 1.0,
            "frame_end": 72.0,
            "approved": True,
            "warnings": [],
        }
    )
    result = await create_animation_feature(gateway).validate_nla_assembly("Rigify")
    _require(result.approved is True, "test assertion failed")
    _require(result.strip_count == 3, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_removes_nla_strip() -> None:
    gateway = FakeGateway(
        {"armature_name": "Rigify", "track_name": "Base", "strip_name": "Walk", "changed": True, "removed": True}
    )
    result = await create_animation_feature(gateway).remove_nla_strip("Rigify", "Base", "Walk")
    _require(result.removed is True, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_pose_bone_keyframe_returns_typed_mutation() -> None:
    gateway = FakeGateway(
        {
            "armature_name": "Armature",
            "bone_name": "upper_arm.L",
            "data_path": "rotation_euler",
            "frame": 12,
            "changed": True,
        }
    )

    result = await create_animation_feature(gateway).insert_pose_bone_keyframe(
        "Armature", "upper_arm.L", 12, "rotation_euler", 2
    )

    _require(result.object_name == "Armature", "test assertion failed")
    _require(result.frame == 12, "test assertion failed")
    _require("upper_arm.L" in result.data_path, "test assertion failed")


@pytest.mark.asyncio
async def test_animation_pose_bone_keyframe_rejects_unsupported_path() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="Unsupported pose bone animation data path"):
        await create_animation_feature(gateway).insert_pose_bone_keyframe("Armature", "Bone", 1, "location.x")

    _require(gateway.codes == [], "test assertion failed")


class _RecordingEmitter:
    def __init__(self) -> None:
        self.events: list[object] = []

    async def emit(self, event: object) -> None:
        self.events.append(event)


@pytest.mark.asyncio
async def test_animation_list_keyframes_delegates_bounded_state() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Cube",
            "action_name": "CubeAction",
            "frame_start": 1,
            "frame_end": 120,
            "current_frame": 12,
            "curves": [{"data_path": "location", "array_index": 0, "keyframes": [{"frame": 1.0, "value": 0.0}]}],
        }
    )

    state = await create_animation_feature(gateway).list_keyframes("Cube", limit=5)

    _require(state.object_name == "Cube", "test assertion failed")
    _require(len(state.curves) == 1, "test assertion failed")
    _require("Cube" in gateway.codes[0], "test assertion failed")


@pytest.mark.asyncio
async def test_animation_vector_index_allows_up_to_255_and_rejects_scalar_over_3() -> None:
    gateway = FakeGateway({"object_name": "Cube", "data_path": "location", "frame": 1, "changed": True})
    feature = create_animation_feature(gateway)

    result = await feature.insert_keyframe("Cube", 1, "location", 10)
    _require(result.changed is True, "test assertion failed")

    with pytest.raises(ValueError, match="index must be between 0 and 3"):
        await feature.insert_keyframe("Cube", 1, "rotation_euler", 4)


@pytest.mark.asyncio
async def test_animation_orchestrator_emits_taxonomy_events() -> None:
    emitter = _RecordingEmitter()
    gateway = FakeGateway(
        {
            "object_name": "Cube",
            "frame_start": 1,
            "frame_end": 50,
            "current_frame": 10,
            "curves": [],
            "data_path": "location",
            "frame": 5,
            "armature_name": "Rig",
            "track_name": "Base",
            "output_action": "Baked_NLA_Assembly",
        }
    )
    feature = create_animation_feature(gateway, event_emitter=emitter)

    await feature.get_state("Cube")
    await feature.insert_keyframe("Cube", 5, "location")
    await feature.set_timeline(1, 50, 10)
    await feature.create_nla_track("Rig", "Base")
    await feature.set_animation_layer("Rig", "Base", influence=0.5)
    await feature.bake_nla_assembly("Rig", 1, 50)

    event_types = [type(event).__name__ for event in emitter.events]
    _require(
        event_types
        == [
            "AnimationStateInspectedEvent",
            "AnimationKeyframeInsertedEvent",
            "AnimationTimelineUpdatedEvent",
            "NlaUpdatedEvent",
            "NlaLayerUpdatedEvent",
            "NlaBakedEvent",
        ],
        f"unexpected events: {event_types}",
    )


@pytest.mark.asyncio
async def test_gateway_non_mapping_raises_runtime_error() -> None:
    gateway = FakeGateway("not a dict")
    feature = create_animation_feature(gateway)

    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.get_state("Cube")
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.insert_keyframe("Cube", 1, "location")
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.set_timeline(1, 50, 10)
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.create_nla_track("Rig", "Base")
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.set_animation_layer("Rig", "Base", influence=0.5)
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.bake_nla_assembly("Rig", 1, 50)
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.list_pose_assets(limit=10)
    with pytest.raises(RuntimeError, match="Gateway returned a non-object"):
        await feature.import_animation_file("walk.fbx")


@pytest.mark.asyncio
async def test_nla_strip_and_layer_validation_bounds_and_enums() -> None:
    gateway = FakeGateway({})
    feature = create_animation_feature(gateway)

    with pytest.raises(ValueError, match="influence must be between"):
        await feature.add_nla_strip("Rig", "Base", "Walk", "Strip1", 1, influence=1.5)
    with pytest.raises(ValueError, match="unsupported NLA blend_type"):
        await feature.add_nla_strip("Rig", "Base", "Walk", "Strip1", 1, blend_type="OVERLAY")
    with pytest.raises(ValueError, match="unsupported NLA extrapolation"):
        await feature.add_nla_strip("Rig", "Base", "Walk", "Strip1", 1, extrapolation="CYCLED")
    with pytest.raises(ValueError, match="at least one of"):
        await feature.set_nla_strip("Rig", "Base", "Strip1")
    with pytest.raises(ValueError, match="influence must be between"):
        await feature.set_nla_strip("Rig", "Base", "Strip1", influence=1.5)
    with pytest.raises(ValueError, match="at least one of"):
        await feature.set_animation_layer("Rig", "Base")
    with pytest.raises(ValueError, match="unsupported NLA blend_type"):
        await feature.set_animation_layer("Rig", "Base", blend_type="OVERLAY")
    _require(gateway.codes == [], "validation should fail before gateway call")


@pytest.mark.asyncio
async def test_nla_bake_and_import_edge_cases() -> None:
    gateway = FakeGateway(
        {
            "source_path": "walk.bvh",
            "importer": "bvh",
            "imported_objects": ["Armature"],
            "action_names": ["Walk"],
            "warnings": [],
        }
    )
    feature = create_animation_feature(gateway)

    with pytest.raises(ValueError, match="invalid NLA bake frame range or step"):
        await feature.bake_nla_assembly("Rig", 24, 1)
    with pytest.raises(ValueError, match="invalid NLA bake frame range or step"):
        await feature.bake_nla_assembly("Rig", 1, 24, step=0)
    with pytest.raises(ValueError, match="source_path must be 1-4096"):
        await feature.import_animation_file("   ")
    with pytest.raises(ValueError, match="source_path must be 1-4096"):
        await feature.import_animation_file("x" * 4097)
    _require(gateway.codes == [], "invalid bake/import args should not call gateway")

    imported = await feature.import_animation_file("walk.bvh")
    _require(imported.importer == "bvh", "test assertion failed")
    _require(imported.action_names == ("Walk",), "test assertion failed")
