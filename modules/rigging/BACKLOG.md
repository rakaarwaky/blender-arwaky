# BACKLOG — rigging

## Progress Overview

Progress tracking for the rigging module. Entries mirror the six domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Rigging-001: Armature

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IRiggingArmatureProtocol` and `RiggingArmatureExecutor` (`inspect_armature`, `create_armature`, `configure_edit_bone`) wired via `RiggingOrchestrator` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Rigging-002: Bone Collections

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IRiggingBoneCollectionProtocol` and `RiggingBoneCollectionExecutor` (`configure_bone_collection`, `assign_bone_to_collection`, `set_bone_color`) wired via `RiggingOrchestrator` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Rigging-003: Pose

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IRiggingPoseProtocol` and `RiggingPoseExecutor` (`set_pose_bone_transform` with Euler/Quaternion/Axis-Angle modes, `reset_pose`, `apply_pose_library`) wired via `RiggingOrchestrator` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Rigging-004: Constraint

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IRiggingConstraintProtocol` and `RiggingConstraintExecutor` (`configure_bone_constraint` supporting all 16 allowlisted constraint types including `IK`, `TRACK_TO`, `DAMPED_TRACK`, `SPLINE_IK`, `CHILD_OF`) wired via `RiggingOrchestrator` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Rigging-005: Shape Key

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IRiggingShapeKeyProtocol` and `RiggingShapeKeyExecutor` (`configure_shape_key` with bounded slider limits and `Basis` protection) wired via `RiggingOrchestrator` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Rigging-006: Deformation

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IRiggingDeformationProtocol` and `RiggingDeformationExecutor` (`get_deformation_state`, `bind_armature_modifier`) wired via `RiggingOrchestrator` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
