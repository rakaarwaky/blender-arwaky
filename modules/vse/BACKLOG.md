# BACKLOG — vse

## Progress Overview

Progress tracking for the vse module. Entries mirror the seven domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Vse-001: Strip & Channel

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseStripProtocol` (`VseStripExecutor`) implements `inspect`, `create_strip` (`COLOR`, `IMAGE`, `MOVIE`, `SOUND`, `SCENE`, `MASK`, `MOVIECLIP`), `remove_strip`, and `configure_channel` with pre-gateway validation |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Vse-002: Timeline Editing

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseTimelineProtocol` (`VseTimelineExecutor`) implements `edit_timeline` (`split`, `slip`, `swap`, `swap_data`, `ripple_trim`, `ripple_delete`, `gap_insert`, `gap_remove`, `snap`, `set_range_to_strips`) and `manage_meta_strip` (`meta_make`, `meta_separate`) |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Vse-003: Effect & Modifier

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseEffectProtocol` (`VseEffectExecutor`) implements `add_effect_strip`, `configure_strip_modifier`, and `apply_fades` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Vse-004: Retiming

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseRetimingProtocol` (`VseRetimingExecutor`) implements `configure_retiming` (`key_add`, `set_speed`, `freeze_frame`, `transition_add`, `reset`) |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Vse-005: Text Strip

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseTextProtocol` (`VseTextExecutor`) implements `create_text_strip`, `configure_text_strip`, and `export_subtitles` (`.srt`/`.vtt`) |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Vse-006: Proxy & Cache

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseProxyProtocol` (`VseProxyExecutor`) implements `configure_proxies`, `rebuild_proxies`, and `refresh_sequencer` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-21 |

### FR-Vse-007: Render

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IVseRenderProtocol` (`VseRenderExecutor`) implements `render` with scene frame/filepath restoration and `match_render_size` |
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
