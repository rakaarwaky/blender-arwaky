# BACKLOG — animation

## Progress Overview

Progress tracking for the animation module. Entries mirror the twelve domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Animation-001: Animation State

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `get_state`, `list_keyframes`, and `list_actions` exist in `AnimationExecutor`; bounded curve/keyframe inspection pending `IAnimationStateProtocol` split |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-002: Keyframe Insertion

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `insert_keyframe`, `insert_pose_bone_keyframe`, and `set_shape_key_keyframe` exist in `AnimationExecutor`; allowlisted data-path validation pending `IAnimationKeyframeProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-003: Timeline

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `set_timeline` (frame start/end/current) exists in `AnimationExecutor`; bounded frame-range validation pending `IAnimationTimelineProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-004: NLA Track & Strip

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `create_nla_track`, `add_nla_strip`, `set_nla_strip`, and `remove_nla_strip` exist in `AnimationNlaExecutor`; NLA strip property bounds pending `INlaTrackStripProtocol` |
| Risk | `AnimationOrchestrator` currently injects single `IWaveFeatureProtocol` for both executors until NLA subsystem is split |
| Updated | 2026-12-20 |

### FR-Animation-005: NLA Layer & Mask

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `set_animation_layer` and `set_animation_mask` exist in `AnimationNlaExecutor`; layer index and bone-name bounds pending `INlaLayerMaskProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-006: NLA Bake & Validation

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `bake_nla_assembly` and `validate_nla_assembly` exist in `AnimationNlaExecutor`; bake-range and validation-limit bounds pending `INlaBakeValidationProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-007: Pose Asset

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `list_pose_assets`, `create_pose_asset`, `apply_pose_asset`, and `blend_pose_asset` exist in `AnimationExecutor`; pose-asset name and blend-factor bounds pending `IAnimationPoseAssetProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-008: Animation Import & Link

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `import_animation_file` and `link_action_to_armature` exist in `AnimationExecutor`; importer allowlist and action-existence checks pending `IAnimationImportLinkProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-009: Driver

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-010: Keying Set

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-011: Action Layer & Slot

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Animation-012: F-Curve Editing

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
