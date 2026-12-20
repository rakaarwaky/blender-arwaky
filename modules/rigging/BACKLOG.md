# BACKLOG — rigging

## Progress Overview

Progress tracking for the rigging module. Entries mirror the six domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Rigging-001: Armature

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Armature bone inspection (`inspect_armature`) exists in `RiggingExecutor`; armature creation and `EditBone` editing pending `IRiggingArmatureProtocol` |
| Risk | `RiggingOrchestrator` currently injects single `IWaveFeatureProtocol` until subsystem protocols are split |
| Updated | 2026-12-20 |

### FR-Rigging-002: Bone Collections

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `BoneCollection` membership or `BoneColor` operations are implemented yet; requires `IRiggingBoneCollectionProtocol` |
| Updated | 2026-12-20 |

### FR-Rigging-003: Pose

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `set_pose_bone_transform` exists in `RiggingExecutor`; quaternion/axis-angle modes, `reset_pose`, and pose library blending pending `IRiggingPoseProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Rigging-004: Constraint

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `configure_bone_constraint` supports 4 basic constraint types (`COPY_LOCATION`, `COPY_ROTATION`, `LIMIT_LOCATION`, `LIMIT_ROTATION`); remaining allowlisted types (`IK`, `TRACK_TO`, `DAMPED_TRACK`, `SPLINE_IK`, `CHILD_OF`, etc.) pending `IRiggingConstraintProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Rigging-005: Shape Key

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `configure_shape_key` (create/update/remove with bounded slider limits and `Basis` protection) implemented in `RiggingExecutor` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Rigging-006: Deformation

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `get_deformation_state` exists in `RiggingExecutor`; explicit `ArmatureModifier` binding (`bind_armature_modifier`) pending `IRiggingDeformationProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
