# BACKLOG — compositor

## Progress Overview

Progress tracking for the compositor module. Entries mirror the eight domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Compositor-001: Input

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorInputProtocol` (`CompositorInputExecutor`) covering all 13 input/metadata node types, path/datablock validation, and `compositor.input.configured` events |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-002: Output

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorOutputProtocol` (`CompositorOutputExecutor`) for `CompositorNodeOutputFile`, `NodeCompositorFileOutputItem`, `CompositorNodeViewer`, and `use_compositor_frames_cache` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-003: Color

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorColorProtocol` (`CompositorColorExecutor`) covering all 21 color grading/conversion nodes, finite parameter checks, and OCIO color space validation |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-004: FX

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorFxProtocol` (`CompositorFxExecutor`) covering all 17 FX/blur/glare/denoise nodes with bounded kernel/iteration validation and Z-pass warnings |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-005: Mask

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorMaskProtocol` (`CompositorMaskExecutor`) for `bpy.data.masks` spline creation and all 16 matte/keying/Cryptomatte nodes |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-006: Transform

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorTransformProtocol` (`CompositorTransformExecutor`) covering all 14 transform/crop/lens/tracking nodes with bounds and clip validation |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-007: Graph

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorGraphProtocol` (`CompositorGraphExecutor`) for graph inspection, `use_nodes` configuration, idempotent socket linking, `Scene.compositor_effects`, and node groups |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Compositor-008: Routing

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented `ICompositorRoutingProtocol` (`CompositorRoutingExecutor`) covering all 5 flow-control/view/normal/tracking routing nodes |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
