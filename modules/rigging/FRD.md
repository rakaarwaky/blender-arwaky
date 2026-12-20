# FRD — Rigging

## Feature Overview

The Rigging feature sits in the Blender character and deformation domain, invoked by the Dispatcher and MCP/CLI surfaces through `RiggingOrchestrator` and delegating Blender execution to the Gateway. It provides bounded, structured armature structure, bone collections, pose transforms, bone constraints, shape keys, and deformation binding operations across six capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Rigging-001: Armature

**Description:** Inspect, create, and edit armature data blocks, bone hierarchies, and edit-bone geometry (`Armature`, `ArmatureBones`, `ArmatureEditBones`, `Bone`, `EditBone`, `bpy.ops.armature.*`).

#### Business Logic
- Inspect `Armature` bones (`name`, `parent`, `children` capped at `64`, `use_deform`, `head_local`, `tail_local`, and active pose vectors) within bounded `limit` (`1..1000`).
- Support creating `Armature` data blocks and adding, renaming, parenting, extruding, subdividing, and symmetrizing `EditBone` entries with finite head/tail coordinates and bounded roll angles.
- Enforce non-empty, unique bone names (`<= 128` chars) and prevent cyclic bone parent hierarchies.

#### Edge Cases
- Target object does not exist or `obj.type != "ARMATURE"`: raise `ValueError` naming the object.
- `limit` outside `1..1000` or zero-length bone (`head == tail`): reject with `ValueError`.
- Assigning a bone's descendant as its parent (hierarchy cycle): reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RiggingArmatureRequestVO` (armature name, bone name, parent name, head/tail coordinates, roll, `use_deform`, `limit`) |
| **Output** | `ArmatureStateVO` or `RiggingMutationVO` reflecting bone hierarchy state |
| **Protocol** | `IRiggingArmatureProtocol` |
| **Method** | `inspect_armature`, `create_armature`, `configure_edit_bone` |
| **Event** | `rigging.armature.mutated` |
| **Error** | `ValueError` for non-armature object, invalid limit, zero-length bone, or parent cycle; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing armature object | Caller invokes `inspect_armature(object_name, limit=100)` | Returns `ArmatureStateVO` with bounded bone metadata and hierarchy |
| Armature in edit/object state | Caller adds an `EditBone` with `head == tail` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Armature inspection and bone mutation latency | <= 200ms |
| Cycle and zero-length bone rejection rate | 100% |

### FR-Rigging-002: Bone Collections

**Description:** Organize armature bones into named bone collections and configure bone display colors (`BoneCollection`, `BoneCollections`, `BoneCollectionMemberships`, `BoneColor`).

#### Business Logic
- Create, rename, and remove `BoneCollection` entries on validated `Armature` data blocks idempotently.
- Assign or unassign `Bone` memberships in collections and toggle collection visibility (`is_visible`) without mutating bone rest transforms.
- Configure `BoneColor` palette presets or custom RGB display colors (`0..1` finite floats) per bone or pose bone.

#### Edge Cases
- Target object is not an armature or does not exist: raise `ValueError`.
- Collection or bone name is missing or exceeds `128` characters: reject with `ValueError`.
- Unassigning a bone not present in the collection: return `RiggingMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RiggingBoneCollectionRequestVO` (armature name, collection name, bone names, visibility flag, bone color preset/RGB) |
| **Output** | `RiggingMutationVO` reflecting collection membership or color state |
| **Protocol** | `IRiggingBoneCollectionProtocol` |
| **Method** | `configure_bone_collection`, `assign_bone_to_collection`, `set_bone_color` |
| **Event** | `rigging.bone_collection.updated` |
| **Error** | `ValueError` for missing armature/bone/collection or invalid color values; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature with bone `Spine` | Caller creates collection `Torso` and assigns `Spine` | `Torso` collection contains `Spine` and `changed=True` |
| Armature object | Caller sets custom `BoneColor` with negative RGB component | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Bone collection mutation latency | <= 200ms |
| Idempotent membership update accuracy | 100% |

### FR-Rigging-003: Pose

**Description:** Inspect, set, and reset pose-bone transforms and pose library states (`Pose`, `PoseBone`, `bpy.ops.pose.*`, `bpy.ops.poselib.*`).

#### Business Logic
- Set finite, bounded pose-bone transforms (`location` in `[-100000, 100000]`, `rotation_euler` in `[-1000*tau, 1000*tau]`, `rotation_quaternion`, `scale` in `[-1000, 1000]`) on validated `PoseBone` targets.
- Support resetting pose transforms (`transforms_clear`) to rest pose for selected bones or the entire armature.
- Support applying or blending pose-library assets (`bpy.ops.poselib.*`) when referenced by validated pose-library action names.

#### Edge Cases
- Target object is not an armature or `bone_name` is missing in `obj.pose.bones`: raise `ValueError`.
- No transform vector (`location`, `rotation_euler`, `scale`) supplied to `set_pose_bone_transform`: reject with `ValueError`.
- Non-finite (`NaN`/`inf`) or wrong-length transform vector: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RiggingPoseRequestVO` (armature name, bone name, location/rotation/scale vectors, rotation mode, reset flag) |
| **Output** | `RiggingMutationVO` reflecting updated pose-bone state |
| **Protocol** | `IRiggingPoseProtocol` |
| **Method** | `set_pose_bone_transform`, `reset_pose` |
| **Event** | `rigging.pose.updated` |
| **Error** | `ValueError` for missing armature/bone, empty transform update, or out-of-bounds vector; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature with pose bone `Arm_L` | Caller invokes `set_pose_bone_transform` with `rotation_euler=[0.0, 0.5, 0.0]` | `Arm_L` rotation mode is set and `changed=True` |
| Armature with pose bone `Arm_L` | Caller invokes `set_pose_bone_transform` with all vectors `None` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Pose transform mutation latency | <= 200ms |
| Out-of-bounds transform vector rejection rate | 100% |

### FR-Rigging-004: Constraint

**Description:** Create, configure, and remove allowlisted bone constraints (`Constraint`, `PoseBoneConstraints`, `CopyLocationConstraint`, `CopyRotationConstraint`, `CopyScaleConstraint`, `LimitLocationConstraint`, `LimitRotationConstraint`, `LimitScaleConstraint`, `TrackToConstraint`, `DampedTrackConstraint`, `LockedTrackConstraint`, `KinematicConstraint`, `SplineIKConstraint`, `StretchToConstraint`, `ChildOfConstraint`, `FollowPathConstraint`, `ArmatureConstraint`, `ActionConstraint`).

#### Business Logic
- Validate constraint type against the allowlisted bone constraint set (`COPY_LOCATION`, `COPY_ROTATION`, `COPY_SCALE`, `LIMIT_LOCATION`, `LIMIT_ROTATION`, `LIMIT_SCALE`, `TRACK_TO`, `DAMPED_TRACK`, `LOCKED_TRACK`, `IK`, `SPLINE_IK`, `STRETCH_TO`, `CHILD_OF`, `FOLLOW_PATH`, `ARMATURE`, `ACTION`).
- Validate `constraint_name` (`1..128` chars), `target_object` existence in `bpy.data.objects`, `subtarget` length (`<= 128` chars), and bounded `influence` (`0.0..1.0`).
- Support configuring IK chain length (`chain_count` `0..128`) and pole target for `KinematicConstraint` (`IK`), and clean constraint removal when `enabled=False`.

#### Edge Cases
- Target armature or `bone_name` does not exist: raise `ValueError`.
- Referenced `target_object` does not exist in `bpy.data.objects`: raise `ValueError`.
- Unsupported `constraint_type` or `influence` outside `[0.0, 1.0]`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RiggingConstraintRequestVO` (armature name, bone name, constraint type, enabled flag, constraint name, target object, subtarget, influence, IK chain count) |
| **Output** | `RiggingMutationVO` with resolved constraint name and state |
| **Protocol** | `IRiggingConstraintProtocol` |
| **Method** | `configure_bone_constraint` |
| **Event** | `rigging.constraint.configured` |
| **Error** | `ValueError` for missing armature/bone/target, unsupported constraint type, or invalid influence; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Armature with pose bone `Hand_L` and target empty `IK_Target` | Caller invokes `configure_bone_constraint` with `type="IK"`, `target_object="IK_Target"` | `IK` constraint is attached with `IK_Target` bound and `changed=True` |
| Armature with pose bone `Hand_L` | Caller passes unsupported `constraint_type="UNKNOWN"` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Bone constraint configuration latency | <= 200ms |
| Unsupported constraint/target rejection rate | 100% |

### FR-Rigging-005: Shape Key

**Description:** Create, configure, evaluate, and remove mesh shape keys and slider bounds (`Key`, `ShapeKey`, `ShapeKeyPoint`).

#### Business Logic
- Validate target object is `MESH` and `shape_key_name` is `1..128` characters.
- Enforce bounded scalar values (`value`, `slider_min`, `slider_max` in `[-10.0, 10.0]`, `slider_min <= slider_max`, and `slider_min <= value <= slider_max`) before mutating `ShapeKey`.
- Protect the `Basis` shape key from removal when `enabled=False`.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- `slider_min > slider_max` or `value` outside `[slider_min, slider_max]`: reject with `ValueError`.
- Caller attempts to remove `Basis` or a non-existent shape key: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RiggingShapeKeyRequestVO` (object name, shape key name, enabled flag, value, slider min, slider max) |
| **Output** | `RiggingMutationVO` reflecting created, updated, or removed shape key |
| **Protocol** | `IRiggingShapeKeyProtocol` |
| **Method** | `configure_shape_key` |
| **Event** | `rigging.shape_key.configured` |
| **Error** | `ValueError` for non-mesh object, out-of-bounds slider/value, or removing `Basis`; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object | Caller invokes `configure_shape_key` with `shape_key_name="Smile"`, `value=0.75` | `Smile` shape key is created/updated with value `0.75` and `changed=True` |
| Mesh object with `Basis` shape key | Caller invokes `configure_shape_key` with `shape_key_name="Basis"`, `enabled=False` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Shape key configuration latency | <= 200ms |
| Slider bounds and `Basis` protection accuracy | 100% |

### FR-Rigging-006: Deformation

**Description:** Inspect mesh deformation stacks and bind/configure `ArmatureModifier` deformation links without automatic skinning heuristics (`ArmatureModifier`, `VertexGroups`).

#### Business Logic
- Inspect `ArmatureModifier` bindings (capped at `64`), associated armature bone constraints (capped at `1000` bones and `32` constraints per bone, total `128` constraints), object constraints, and shape keys (capped at `128`).
- Bind, configure, or unbind `ArmatureModifier` (`use_vertex_groups`, `use_bone_envelopes`, `use_deform_preserve_volume`, `vertex_group`, `invert_vertex_group`) on validated `MESH` objects referencing validated `ARMATURE` objects.
- Keep deformation binding explicit—never invoke automatic voxel/heat-map weighting heuristics implicitly.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Referenced armature object does not exist or `obj.type != "ARMATURE"`: raise `ValueError`.
- Disabling an `ArmatureModifier` that is not attached: return `RiggingMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RiggingDeformationRequestVO` (mesh object name, armature object name, enabled flag, preserve volume flag, vertex group name) |
| **Output** | `DeformationStateVO` or `RiggingMutationVO` with deformation stack details |
| **Protocol** | `IRiggingDeformationProtocol` |
| **Method** | `get_deformation_state`, `bind_armature_modifier` |
| **Event** | `rigging.deformation.updated` |
| **Error** | `ValueError` for non-mesh target or missing/non-armature modifier target; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object bound to an armature | Caller invokes `get_deformation_state(object_name)` | Returns `DeformationStateVO` with armature modifiers, constraints, and shape keys |
| Mesh object | Caller invokes `bind_armature_modifier` referencing a non-armature object | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Deformation inspection and binding latency | <= 200ms |
| Target type validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `RiggingOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `inspect_armature`, `set_pose_bone_transform`, `configure_bone_constraint`, `configure_shape_key`, `get_deformation_state`, `execute` |
| Request | `RiggingArmatureRequestVO`, `RiggingBoneCollectionRequestVO`, `RiggingPoseRequestVO`, `RiggingConstraintRequestVO`, `RiggingShapeKeyRequestVO`, `RiggingDeformationRequestVO` |
| Response | `ArmatureStateVO`, `DeformationStateVO`, `RiggingMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
