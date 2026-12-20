# BACKLOG — modeling

## Progress Overview

Progress tracking for the modeling module. Entries mirror the ten domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Modeling-001: Mesh Inspection

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `get_statistics` and `validate` implemented in legacy `MeshExecutor` |
| In Progress | Migration to `modules/modeling` under `IModelingInspectionProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-002: Primitive Creation

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `ICreatePrimitiveProtocol` implemented in legacy `object` module |
| In Progress | Consolidation with mesh primitive operations under `IModelingPrimitiveProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-003: Topology

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-004: Mesh Cleanup

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Partial cleanup helpers in legacy `mesh` module; full migration to `IModelingCleanupProtocol` pending |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-005: Normals

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Partial normal helpers in legacy `mesh` module; full migration to `IModelingNormalsProtocol` pending |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-006: Mesh Transform

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-007: Object Transform

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `ISetObjectTransformProtocol` implemented in legacy `object` module |
| In Progress | Migration to `modules/modeling` under `IModelingObjectTransformProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-008: Modifier

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IApplyModifierProtocol` implemented in legacy `object` module |
| In Progress | Expansion to full modifier lifecycle under `IModelingModifierProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-009: UV Layout

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Partial UV helpers in legacy `mesh` module; full migration to `IModelingUvLayoutProtocol` pending |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Modeling-010: Vertex Attribute

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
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
