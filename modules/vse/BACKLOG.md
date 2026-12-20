# BACKLOG — vse

## Progress Overview

Progress tracking for the vse module. Entries mirror the seven domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Vse-001: Strip & Channel

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Strip inspection (`inspect`), creation for `COLOR`/`IMAGE`/`MOVIE`/`SOUND` (`create_strip`), and removal (`remove_strip`) exist in `VseExecutor`; `SCENE`/`MASK`/`MOVIECLIP` strips and channel configuration pending `IVseStripProtocol` |
| Risk | `VseOrchestrator` currently injects single `IWaveFeatureProtocol` until subsystem protocols are split |
| Updated | 2026-12-20 |

### FR-Vse-002: Timeline Editing

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `split`, `slip`, `swap`, `ripple_*`, `gap_*`, or `meta_make`/`meta_separate` operations are implemented yet; requires `IVseTimelineProtocol` |
| Updated | 2026-12-20 |

### FR-Vse-003: Effect & Modifier

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No transition/effect strips, `fades_add`, or strip modifiers are implemented yet; requires `IVseEffectProtocol` |
| Updated | 2026-12-20 |

### FR-Vse-004: Retiming

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No retiming keys, speed segments, or freeze frames are implemented yet; requires `IVseRetimingProtocol` |
| Updated | 2026-12-20 |

### FR-Vse-005: Text Strip

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No text strip creation, typography configuration, or `export_subtitles` are implemented yet; requires `IVseTextProtocol` |
| Updated | 2026-12-20 |

### FR-Vse-006: Proxy & Cache

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No proxy enable/rebuild or sequencer cache controls are implemented yet; requires `IVseProxyProtocol` |
| Updated | 2026-12-20 |

### FR-Vse-007: Render

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Sequence rendering (`render`) with scene frame/filepath restoration exists in `VseExecutor`; `match_render_size` pending `IVseRenderProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
