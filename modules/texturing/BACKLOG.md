# BACKLOG — texturing

## Progress Overview

Progress tracking for the texturing module. Entries mirror the six domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Texturing-001: Image Management

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented and verified in PR 5: create/open/resize/reload/transform image data-blocks with security path validation, dimension/color-space bounds, and `IValidatePathProtocol` delegation |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Texturing-002: Texture Paint

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented and verified in PR 5: paint slot configuration, texture paint brush strokes, and projected image painting with slot/color/stroke bounds |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Texturing-003: Vertex Paint

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented and verified in PR 5: vertex color set/smooth/dirt-bake/adjust with layer name, blur strength, dirt angle, and HSV/LEVELS operation bounds |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Texturing-004: Weight Paint

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented and verified in PR 5: vertex weight set/gradient/assign-from-bones with weight range (0.0..1.0), gradient point count (<= 2), and mode bounds |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Texturing-005: Procedural Texture

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented and verified in PR 5: procedural texture creation and node-tree configuration with texture-type allowlist and node-count bounds (<= 256) |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Texturing-006: UDIM & Render Slots

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Implemented and verified in PR 5: UDIM tile add/remove (tile 1001..2000) and render slot add/clear/cycle/set (index 0..32) |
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
