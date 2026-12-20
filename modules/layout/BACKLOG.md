# BACKLOG — layout

## Progress Overview

Progress tracking for the layout module. Entries mirror the seven domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Layout-001: Scene Inspection

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `ISceneInspectionProtocol` and `IGetObjectInfoProtocol` implemented in legacy `scene` and `object` modules |
| In Progress | Consolidation into `modules/layout` under `ILayoutInspectionProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Layout-002: Collection Hierarchy

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Layout-003: Asset Placement

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IPlaceAssetProtocol` implemented in legacy `object` module |
| In Progress | Migration to `modules/layout` under `ILayoutPlacementProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Layout-004: Object Deletion

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IDeleteObjectProtocol` implemented in legacy `object` module |
| In Progress | Migration to `modules/layout` under `ILayoutDeletionProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Layout-005: Scene Cleanup

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `ISceneCleanupProtocol` implemented in legacy `scene` module |
| In Progress | Migration to `modules/layout` under `ILayoutCleanupProtocol` |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Layout-006: Workspace & Screen

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Layout-007: Viewport Navigation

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
