# FRD — Animation

## Feature Overview

The Animation feature sits in the Blender motion domain, invoked by the Dispatcher and MCP/CLI surfaces through `AnimationOrchestrator` and delegating execution to `AnimationExecutor` and `AnimationNlaExecutor`. It provides bounded, structured timeline/keyframe state, keyframe insertion, NLA track/strip/layer/mask assembly, pose-asset application, shape-key keyframing, animation import/linking, drivers, keying sets, action layers/slots, and F-curve editing across twelve capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Animation-001: Animation State

**Description:** Inspect animation state, keyframe curves, and actions for objects and armatures (`AnimationData`, `Action`, `FCurve`, `FCurveKeyframePoints`, `Keyframe`, `bpy.ops.anim.*`, `bpy.ops.graph.*`).

#### Business Logic
- Query `object.animation_data.action` and `action.fcurves` within bounded `limit` (`1..1000`), returning curve `data_path`, `array_index`, and bounded keyframe points (`frame`, `value`, `index`).
- Return `AnimationStateVO` containing `object_name`, `action_name`, `frame_start`, `frame_end`, `frame_current`, and `curves`.
- List scene-wide actions (`bpy.data.actions`) within bounded `limit` and optional armature filter.

#### Edge Cases
- Target object does not exist or has no `animation_data.action`: return `AnimationStateVO` with empty curves.
- `limit` outside `1..1000`: reject with `ValueError`.
- Armature filter references a non-armature object: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationStateRequestVO` (object name, armature filter, `limit`) |
| **Output** | `AnimationStateVO` with bounded curve data; `list_actions` returns `tuple[AnimationActionVO, ...]` |
| **Protocol** | `IAnimationStateProtocol` |
| **Method** | `get_state`, `list_actions`, `list_keyframes` |
| **Event** | `animation.state.inspected` |
| **Error** | `ValueError` for invalid limit or missing object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Object with 2 FCurves | Caller invokes `get_state(object_name, limit=100)` | Returns `AnimationStateVO` containing both curves and bounded keyframes |
| Empty scene | Caller invokes `get_state("Ghost")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| State inspection latency | <= 200ms |
| Bounded-list accuracy | 100% |

### FR-Animation-002: Keyframe Insertion

**Description:** Insert object, pose-bone, and shape-key keyframes on validated data paths (`Keyframe`, `KeyframeInsert`, `bpy.ops.anim.*`).

#### Business Logic
- Validate `object_name` and `data_path` against the allowlisted set (`location`, `rotation_euler`, `rotation_quaternion`, `scale`, `visibility`, `value`).
- Enforce bounded `frame` (`-100000..100000`), bounded `index` (`0..255` for vectors, `None` for scalars), and validated armature + bone refs for pose-bone keyframes.
- For `insert_pose_bone_keyframe`, validate `bone_name` exists in `obj.pose.bones` before calling `pose_bone.keyframe_insert`.
- For shape-key keyframes (`set_shape_key_keyframe`), validate `mesh_name`, `shape_key_name` (`1..128` chars), `value` (`-10.0..10.0`), and `frame`.

#### Edge Cases
- Target object or bone does not exist: raise `ValueError` naming the missing ref.
- `data_path` outside the allowlist: reject with `ValueError`.
- `value` outside `-10.0..10.0` for shape key: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationKeyframeRequestVO` (object name, frame, data path, index, armature ref, bone ref, shape key name/value) |
| **Output** | `AnimationMutationVO` with `object_name`, `data_path`, `frame`, `changed` |
| **Protocol** | `IAnimationKeyframeProtocol` |
| **Method** | `insert_keyframe`, `insert_pose_bone_keyframe`, `set_shape_key_keyframe` |
| **Event** | `animation.keyframe.inserted` |
| **Error** | `ValueError` for missing ref, invalid path, or out-of-bounds frame/value; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Object with valid location data path | Caller invokes `insert_keyframe(frame=10, data_path="location")` | Keyframe inserted at frame `10` and `changed=True` |
| Armature with pose bone `Arm_L` | Caller invokes `insert_pose_bone_keyframe(bone_name="Arm_L", frame=1, data_path="location")` | Pose-bone keyframe inserted and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Keyframe insertion latency | <= 200ms |
| Out-of-bounds frame/value rejection rate | 100% |

### FR-Animation-003: Timeline

**Description:** Configure scene timeline frame range and current frame playback position (`bpy.context.scene.frame_start`, `frame_end`, `frame_current`, `bpy.ops.anim.*`).

#### Business Logic
- Validate `frame_start` and `frame_end` within `-100000..100000` with `frame_end >= frame_start`.
- Set `bpy.context.scene.frame_start`, `frame_end`, and optional `frame_current` (within the range) in a single gateway call.
- Return `AnimationMutationVO` reflecting the updated timeline state.

#### Edge Cases
- `frame_end < frame_start`: reject with `ValueError`.
- `frame_current` outside `[frame_start, frame_end]`: reject with `ValueError`.
- Non-integer or non-finite frame values: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationTimelineRequestVO` (frame start, frame end, optional current frame) |
| **Output** | `AnimationMutationVO` with updated `frame_start`, `frame_end`, `frame_current` |
| **Protocol** | `IAnimationTimelineProtocol` |
| **Method** | `set_timeline` |
| **Event** | `animation.timeline.updated` |
| **Error** | `ValueError` for invalid frame range; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene at default frame range | Caller invokes `set_timeline(frame_start=1, frame_end=120, current_frame=60)` | Scene frame range is `1..120`, current frame is `60`, `changed=True` |
| Any scene | Caller passes `frame_start=50`, `frame_end=10` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Timeline mutation latency | <= 200ms |
| Frame-range validation accuracy | 100% |

### FR-Animation-004: NLA Track & Strip

**Description:** Create, configure, and remove NLA tracks, strips, and strip-level blend settings (`NlaTrack`, `NlaTracks`, `NlaStrip`, `NlaStrips`, `ActionStrip`, `ActionKeyframeStrip`, `bpy.ops.nla.*`).

#### Business Logic
- Create bounded `NlaTrack` entries on validated armature objects (`animation_data_create` called if missing).
- Add `NlaStrip` entries from validated `Action` refs with bounded frame ranges (`-100000..100000`), `scale` (`0.0..10.0`), `repeat` (`1..100`), `blend_in/out` (`0.0..100.0`), `influence` (`0.0..1.0`), and `blend_type` enum (`REPLACE`, `ADD`, `OVERWRITE`).
- Support updating strip properties (`set_nla_strip`), removing strips (`remove_nla_strip`), and toggling solo/mute on tracks.

#### Edge Cases
- Target armature does not exist or is not an `ARMATURE` object: raise `ValueError`.
- `Action` ref does not exist in `bpy.data.actions`: raise `ValueError`.
- `repeat < 1` or `scale` outside `0.0..10.0`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `NlaTrackVO` / `NlaStripVO` (armature name, track name, strip name, action name, frame start/end, scale, repeat, blend in/out, influence, blend type, solo/mute flags) |
| **Output** | `NlaMutationVO` or `NlaStripVO` reflecting NLA state |
| **Protocol** | `INlaTrackStripProtocol` |
| **Method** | `create_nla_track`, `add_nla_strip`, `set_nla_strip`, `remove_nla_strip` |
| **Event** | `animation.nla.updated` |
| **Error** | `ValueError` for missing armature/action, out-of-bounds scale/repeat; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature with existing `Action` | Caller invokes `create_nla_track(track_name="Walk")` | `Walk` track is added and `changed=True` |
| Armature with `Action` `Run` | Caller invokes `add_nla_strip(track_name="Walk", action_name="Run", frame_start=1, frame_end=120)` | Strip is added to `Walk` track and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| NLA track/strip mutation latency | <= 250ms |
| Out-of-bounds NLA parameter rejection rate | 100% |

### FR-Animation-005: NLA Layer & Mask

**Description:** Configure NLA animation layers and per-strip bone masks (`ActionLayer`, `ActionLayers`, `NlaMaskVO`, `bpy.ops.nla.*`).

#### Business Logic
- Create, rename, and toggle `ActionLayer` entries on validated `AnimationData` blocks.
- Support bounded layer switching (`set_animation_layer`) with validated layer index (`0..64`).
- Configure `NlaMaskVO` bone visibility on a validated strip by passing a bounded `bone_names` list (`<= 256` entries, each `<= 128` chars).

#### Edge Cases
- Target armature does not exist: raise `ValueError`.
- Layer index exceeds `64` or bone name exceeds `128` chars: reject with `ValueError`.
- Bone name not present in `obj.pose.bones`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `NlaLayerVO` / `NlaMaskVO` (armature name, layer index/name, strip ref, bone names) |
| **Output** | `NlaMutationVO` reflecting layer or mask state |
| **Protocol** | `INlaLayerMaskProtocol` |
| **Method** | `set_animation_layer`, `set_animation_mask` |
| **Event** | `animation.nla_layer.updated` |
| **Error** | `ValueError` for missing armature, invalid layer index, or unknown bone; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature with NLA strip on `Walk` track | Caller invokes `set_animation_mask(bone_names=["Arm_L", "Arm_R"])` | Mask is set on the strip and `changed=True` |
| Armature with NLA strip | Caller passes `layer_index=100` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| NLA layer/mask mutation latency | <= 200ms |
| Bone-name validation accuracy | 100% |

### FR-Animation-006: NLA Bake & Validation

**Description:** Bake NLA assemblies to base actions and validate assembly consistency (`NlaBakeVO`, `NlaValidationVO`, `bpy.ops.nla.*`).

#### Business Logic
- Validate armature ref and `Action` target name (`1..256` chars) before invoking `bake_nla_assembly`.
- Support bounded bake range (`frame_start..frame_end` within `-100000..100000`) and `overwrite` flag.
- Support `validate_nla_assembly` returning `NlaValidationVO(valid=True/False)` with bounded findings (`limit` `1..1000`), including orphaned strips, overlapping masks, and empty tracks.

#### Edge Cases
- Target armature does not exist: raise `ValueError`.
- Bake range is inverted (`frame_start > frame_end`): reject with `ValueError`.
- `limit` outside `1..1000`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `NlaBakeVO` / `NlaValidationRequestVO` (armature name, target action name, bake frame range, overwrite flag, validation limit) |
| **Output** | `NlaMutationVO` or `NlaValidationVO` |
| **Protocol** | `INlaBakeValidationProtocol` |
| **Method** | `bake_nla_assembly`, `validate_nla_assembly` |
| **Event** | `animation.nla.baked` / `animation.nla.validated` |
| **Error** | `ValueError` for missing armature, invalid range, or out-of-bounds limit; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature with 2 NLA tracks | Caller invokes `bake_nla_assembly(target_action="BakedWalk", frame_start=1, frame_end=120)` | `BakedWalk` action is created and `changed=True` |
| Armature with valid NLA assembly | Caller invokes `validate_nla_assembly(limit=100)` | Returns `NlaValidationVO(valid=True)` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| NLA bake latency | <= 1s |
| Validation accuracy | 100% |

### FR-Animation-007: Pose Asset

**Description:** Create, list, apply, and blend pose-library assets (`KeyingSet`, `KeyingSetInfo`, `KeyingSetPath`, `bpy.ops.poselib.*`).

#### Business Logic
- Validate `armature_name` and `pose_name` (`1..128` chars) before creating a `KeyingSet` on the armature's `KeyingSets` data block.
- Support listing pose assets (`list_pose_assets`) within bounded `limit` and optional catalog path.
- Support applying (`apply_pose_asset`) and blending (`blend_pose_asset` with `blend_factor` `0.0..1.0` and `flipped` flag) pose assets on validated armatures.

#### Edge Cases
- Target armature does not exist: raise `ValueError`.
- `pose_name` exceeds `128` chars: reject with `ValueError`.
- `blend_factor` outside `0.0..1.0`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationPoseAssetRequestVO` (armature name, pose name, catalog path, blend factor, flipped flag) |
| **Output** | `AnimationPoseAssetStateVO` or `AnimationMutationVO` |
| **Protocol** | `IAnimationPoseAssetProtocol` |
| **Method** | `list_pose_assets`, `create_pose_asset`, `apply_pose_asset`, `blend_pose_asset` |
| **Event** | `animation.pose_asset.applied` |
| **Error** | `ValueError` for missing armature, oversized name, or out-of-bounds blend factor; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature `Rig` | Caller invokes `create_pose_asset(pose_name="T-Pose")` | `T-Pose` keying set is created and `changed=True` |
| Armature with `T-Pose` asset | Caller invokes `blend_pose_asset(asset_name="T-Pose", blend_factor=0.5)` | Pose is blended at `50%` and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Pose asset mutation latency | <= 200ms |
| Blend factor validation accuracy | 100% |

### FR-Animation-008: Animation Import & Link

**Description:** Import animation files and link actions to armature objects (`bpy.ops.import_anim.*`, `bpy.ops.action.*`, `bpy.data.actions`).

#### Business Logic
- Validate `source_path` against `IValidatePathProtocol` (read access) before invoking `import_animation_file`.
- Support bounded importer selection (`fbx`, `glb`, `gltf`, `dae`, `obj`) and reject unsupported formats.
- Support `link_action_to_armature` with validated `armature_name` (`ARMATURE` object) and `action_name` (must exist in `bpy.data.actions`).

#### Edge Cases
- `source_path` does not exist or fails security validation: raise `ValueError`/`RuntimeError`.
- Unsupported importer (`unknown_format`): reject with `ValueError`.
- `action_name` not found in `bpy.data.actions`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationImportRequestVO` (source path, importer) and `AnimationActionLinkRequestVO` (armature name, action name) |
| **Output** | `AnimationImportVO` or `AnimationActionLinkVO` |
| **Protocol** | `IAnimationImportLinkProtocol` |
| **Method** | `import_animation_file`, `link_action_to_armature` |
| **Event** | `animation.imported` / `animation.action_linked` |
| **Error** | `ValueError` for missing file or unknown action; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Valid `.fbx` file on disk | Caller invokes `import_animation_file(source_path, importer="fbx")` | File is imported and `AnimationImportVO` returned |
| Armature `Rig` with `Action` `Walk` | Caller invokes `link_action_to_armature(armature_name="Rig", action_name="Walk")` | `Walk` is linked to `Rig` and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Import latency | <= 2s |
| Unsupported format rejection rate | 100% |

### FR-Animation-009: Driver

**Description:** Add, copy, and remove F-curve drivers and driver variables (`bpy.ops.anim.driver_button_*`, `Driver`, `DriverTarget`, `DriverVariable`, `AnimDataDrivers`).

#### Business Logic
- Validate target `object_name` and `data_path` (`location`, `rotation_euler`, `rotation_quaternion`, `scale`) before adding a driver.
- Support `driver_button_add` with validated driver variable names (`1..128` chars, Python identifier syntax) and `target_object`/`target_property` refs resolved in `bpy.data`.
- Support `copy_driver_button` from a validated source curve and `driver_button_remove` on a validated target curve.
- Reject any driver expression that is not a finite Python identifier list (`<= 256` chars).

#### Edge Cases
- Target object or data path does not exist: raise `ValueError` naming the missing ref.
- `target_object` does not exist in `bpy.data.objects`: raise `ValueError`.
- Driver variable name is not a valid Python identifier or exceeds `128` chars: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationDriverRequestVO` (object name, data path, driver variable name, target object, target property, operation) |
| **Output** | `AnimationMutationVO` with `changed` flag |
| **Protocol** | `IAnimationDriverProtocol` |
| **Method** | `add_driver`, `copy_driver`, `remove_driver` |
| **Event** | `animation.driver.updated` |
| **Error** | `ValueError` for missing ref, invalid variable name, or unknown target; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Object with location channel | Caller invokes `add_driver(data_path="location", target_object="Sun", target_property="location")` | Driver is attached to the location channel and `changed=True` |
| Object with location channel | Caller passes `driver_variable="1invalid"` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Driver mutation latency | <= 200ms |
| Invalid variable/target rejection rate | 100% |

### FR-Animation-010: Keying Set

**Description:** Create, populate, and remove keying sets and their path entries (`bpy.ops.anim.keying_set_*`, `KeyingSet`, `KeyingSetPath`, `KeyingSetPaths`).

#### Business Logic
- Validate `keying_set_name` (`1..128` chars) and target `armature_name` before creating a `KeyingSet` on `armature.keying_sets`.
- Support `keying_set_path_add` / `keying_set_path_remove` with validated path names (`<= 128` chars) referencing `PoseBone` or object data properties.
- Support `keying_set_export` to a validated file path (`.blend` or `.json`, `<= 4096` chars).

#### Edge Cases
- Target armature does not exist: raise `ValueError`.
- `keying_set_name` or path name exceeds `128` chars: reject with `ValueError`.
- Export path is a directory or exceeds `4096` chars: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationKeyingSetRequestVO` (armature name, keying set name, path names, export path, operation) |
| **Output** | `AnimationMutationVO` with `changed` flag |
| **Protocol** | `IAnimationKeyingSetProtocol` |
| **Method** | `create_keying_set`, `add_keying_set_path`, `remove_keying_set`, `export_keying_set` |
| **Event** | `animation.keying_set.updated` |
| **Error** | `ValueError` for missing armature, oversized name, or invalid export path; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature `Rig` | Caller invokes `create_keying_set(keying_set_name="Attack")` | `Attack` keying set is created and `changed=True` |
| Armature `Rig` with `Attack` keying set | Caller invokes `add_keying_set_path(path="pose.bones[Arm_L].location")` | Path is added to `Attack` and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Keying set mutation latency | <= 200ms |
| Name validation accuracy | 100% |

### FR-Animation-011: Action Layer & Slot

**Description:** Manage action layers, slots, and slot assignment to data blocks (`ActionLayers`, `ActionLayer`, `ActionSlots`, `ActionSlot`, `bpy.ops.action.stash`, `bpy.ops.anim.slot_new_for_id`, `slot_channels_move_to_new_action`).

#### Business Logic
- Validate `action_name` and `layer_name` (`1..128` chars) before creating or renaming an `ActionLayer` on `bpy.data.actions`.
- Support `action.stash` (duplicate the active action and detach the current channels) with a validated new action name.
- Support `slot_new_for_id` to create a dedicated `ActionSlot` for a specific `ID` data block, and `slot_channels_move_to_new_action` to migrate channels between actions.

#### Edge Cases
- Target action does not exist in `bpy.data.actions`: raise `ValueError` naming the action.
- `layer_name` or action name exceeds `128` chars: reject with `ValueError`.
- `slot_channels_move_to_new_action` invoked without a valid target action: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationActionLayerRequestVO` (action name, layer name, slot id, target action name, operation) |
| **Output** | `AnimationMutationVO` with `changed` flag |
| **Protocol** | `IAnimationActionLayerProtocol` |
| **Method** | `create_action_layer`, `stash_action`, `create_action_slot`, `move_slot_channels` |
| **Event** | `animation.action_layer.updated` |
| **Error** | `ValueError` for missing action, oversized name, or invalid slot target; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing `Action` `Walk` | Caller invokes `create_action_layer(action_name="Walk", layer_name="Layers")` | `Layers` action layer is created and `changed=True` |
| Existing `Action` `Walk` | Caller invokes `stash_action(new_action_name="Walk_2")` | `Walk_2` is created as a stashed copy of `Walk` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Action layer/slot mutation latency | <= 200ms |
| Missing action rejection rate | 100% |

### FR-Animation-012: F-Curve Editing

**Description:** Smooth, ease, decimate, and convert F-curves (`bpy.ops.graph.*`, `bpy.ops.action.*`, `FCurve`, `FCurveKeyframePoints`, `FCurveModifiers`).

#### Business Logic
- Validate target `action_name` and bounded `curve_names` list (`<= 256` entries, each `<= 128` chars) before invoking F-curve edits.
- Support `graph.smooth` and `graph.decimate` with bounded `factor` (`0.0..1.0`) and `iterations` (`1..100`).
- Support `graph.easing_type` / `action.easing_type` with validated enum values (`SINE`, `CUBIC`, `CUBIC_EASE_IN`, `CUBIC_EASE_OUT`, `CUBIC_EASE_IN_OUT`, `LINEAR`, `BOUNCE`, `ELASTIC`, `WAVE`, `QUAD`, `QUART`, `QUINT`, `CIRC`).
- Support `graph.interpolation_type`, `graph.handle_type`, and `graph.extrapolation_type` with validated enums.
- Support `graph.keys_to_samples` / `samples_to_keys` for curve conversion with bounded sample counts.

#### Edge Cases
- Target action does not exist: raise `ValueError`.
- `curve_name` not present in `action.fcurves`: reject with `ValueError` naming the missing curve.
- `factor` outside `0.0..1.0` or `iterations` outside `1..100`: reject with `ValueError`.
- Unsupported easing/interpolation/handle/extrapolation enum: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AnimationFCurveEditRequestVO` (action name, curve names, operation, easing/interpolation/handle/extrapolation type, smooth/decimate factor, iterations) |
| **Output** | `AnimationMutationVO` with `changed` flag |
| **Protocol** | `IAnimationFCurveEditProtocol` |
| **Method** | `smooth_curves`, `decimate_curves`, `set_curve_easing`, `set_curve_interpolation`, `convert_samples` |
| **Event** | `animation.fcurve.edited` |
| **Error** | `ValueError` for missing action/curve, out-of-bounds factor/iterations, or unsupported enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| `Action` `Walk` with `location` F-curve | Caller invokes `smooth_curves(curve_names=["location"], factor=0.5)` | Curve is smoothed and `changed=True` |
| `Action` `Walk` | Caller passes `curve_names=["nonexistent"]` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| F-curve edit latency | <= 250ms |
| Invalid curve/enum rejection rate | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `AnimationOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `get_state`, `insert_keyframe`, `set_timeline`, `insert_pose_bone_keyframe`, `list_keyframes`, `list_actions`, `import_animation_file`, `link_action_to_armature`, `list_pose_assets`, `create_pose_asset`, `apply_pose_asset`, `blend_pose_asset`, `set_shape_key_keyframe`, `create_nla_track`, `add_nla_strip`, `set_nla_strip`, `set_animation_layer`, `set_animation_mask`, `remove_nla_strip`, `bake_nla_assembly`, `validate_nla_assembly`, `add_driver`, `copy_driver`, `remove_driver`, `create_keying_set`, `add_keying_set_path`, `remove_keying_set`, `export_keying_set`, `create_action_layer`, `stash_action`, `create_action_slot`, `move_slot_channels`, `smooth_curves`, `decimate_curves`, `set_curve_easing`, `set_curve_interpolation`, `convert_samples`, `execute` |
| Request | `AnimationStateRequestVO`, `AnimationKeyframeRequestVO`, `AnimationTimelineRequestVO`, `NlaTrackVO`, `NlaStripVO`, `NlaLayerVO`, `NlaMaskVO`, `NlaBakeVO`, `AnimationPoseAssetRequestVO`, `AnimationImportRequestVO`, `AnimationDriverRequestVO`, `AnimationKeyingSetRequestVO`, `AnimationActionLayerRequestVO`, `AnimationFCurveEditRequestVO` |
| Response | `AnimationStateVO`, `AnimationMutationVO`, `NlaMutationVO`, `NlaValidationVO`, `AnimationImportVO`, `AnimationActionLinkVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
