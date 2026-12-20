# FRD — Video Sequence Editor

## Feature Overview

The VSE feature sits in the Blender non-linear video editing domain, invoked by the Dispatcher and MCP/CLI surfaces through `VseOrchestrator` and delegating Blender execution to the Gateway while coordinating long-running renders with Job and path checks with Security. It provides bounded, structured strip creation, timeline editing, effects/modifiers, retiming, text/subtitle strips, proxy/cache management, and sequence rendering across seven capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Vse-001: Strip & Channel

**Description:** Inspect, create, rename, lock, mute, and remove VSE strips and timeline channels (`SequenceEditor`, `SequenceTimelineChannel`, `MovieClipStrip`, `COLOR`, `IMAGE`, `MOVIE`, `SOUND`, `SCENE`, `MASK`, `TEXT`).

#### Business Logic
- Inspect `scene.sequence_editor` strips within bounded `limit` (`1..1000`), returning strip name, type, channel (`1..128`), `frame_final_start`, `frame_final_end`, and resolved `filepath`.
- Create validated strips (`COLOR`, `IMAGE`, `MOVIE`, `SOUND`, `SCENE`, `MASK`, `MOVIECLIP`) on bounded channels (`1..128`) and frame ranges (`-100000..100000`, `frame_end > frame_start`).
- Verify local media file existence before creating `IMAGE`, `MOVIE`, or `SOUND` strips, and support clean strip removal and channel renaming (`rename_channel`).

#### Edge Cases
- Media `filepath` is missing or does not exist on disk: raise `ValueError` or `FileNotFoundError` before mutating `sequence_editor`.
- `channel` outside `1..128`, `strip_name` empty or `> 128` chars, or `frame_end <= frame_start`: reject with `ValueError`.
- `remove_strip` called for a non-existent strip or uninitialized `sequence_editor`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseStripRequestVO` (strip type, strip name, filepath, channel, frame start/end, lock/mute flags, limit) |
| **Output** | `SequenceStateVO` or `SequenceMutationVO` reflecting strip and channel state |
| **Protocol** | `IVseStripProtocol` |
| **Method** | `inspect`, `create_strip`, `remove_strip`, `configure_channel` |
| **Event** | `vse.strip.mutated` |
| **Error** | `ValueError` for invalid type/channel/frames or missing strip; `FileNotFoundError` for missing media; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with valid MP4 file | Caller invokes `create_strip` with `type="MOVIE"`, `channel=1`, `frame_start=1`, `frame_end=100` | Movie strip is created and `SequenceMutationVO(changed=True)` is returned |
| Empty scene | Caller invokes `create_strip` with `type="IMAGE"` and missing `filepath` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Strip inspection and creation latency | <= 250ms |
| Missing media and bounds rejection rate | 100% |

### FR-Vse-002: Timeline Editing

**Description:** Perform non-destructive timeline edits, cuts, slips, swaps, gaps, and meta-strip grouping (`bpy.ops.sequencer.split`, `slip`, `swap`, `ripple_trim`, `ripple_delete`, `gap_insert`, `gap_remove`, `meta_make`, `meta_separate`, `snap`, `set_range_to_strips`).

#### Business Logic
- Validate target strip names and bounded frame offsets/cut frames (`-100000..100000`) before invoking timeline operations.
- Support `split` (`SOFT`/`HARD`), `slip` (bounded frame offset), `swap` / `swap_data`, `ripple_trim` / `ripple_delete`, and `gap_insert` / `gap_remove`.
- Support grouping validated strips into a meta-strip (`meta_make`) and ungrouping (`meta_separate`), plus syncing scene frame bounds (`set_range_to_strips`).

#### Edge Cases
- Target strip does not exist in `sequence_editor`: raise `ValueError` naming the missing strip.
- `split` frame lies outside `[strip.frame_final_start, strip.frame_final_end]`: reject with `ValueError`.
- `meta_make` invoked with fewer than two strips or locked strips: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseTimelineRequestVO` (operation, strip names, cut/slip frame, split mode, gap frames) |
| **Output** | `SequenceMutationVO` reflecting timeline edit result |
| **Protocol** | `IVseTimelineProtocol` |
| **Method** | `edit_timeline`, `manage_meta_strip` |
| **Event** | `vse.timeline.edited` |
| **Error** | `ValueError` for missing/locked strip, out-of-range split frame, or invalid meta group; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Movie strip spanning frames `1..100` | Caller invokes `edit_timeline` with `operation="split"`, `frame=50` | Strip is split into two strips at frame `50` and `changed=True` |
| Movie strip spanning frames `1..100` | Caller invokes `split` at frame `200` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Timeline edit operation latency | <= 200ms |
| Out-of-bounds cut/slip rejection rate | 100% |

### FR-Vse-003: Effect & Modifier

**Description:** Attach and configure VSE transition/effect strips and per-strip color/audio/compositor modifiers (`bpy.ops.sequencer.effect_strip_add`, `fades_add`, `crossfade_sounds`, `strip_modifier_add`, `strip_modifier_add_node_group`, `SequencerCompositorModifierData`, `SequencerTonemapModifierData`).

#### Business Logic
- Validate effect strip types (`CROSS`, `GAMMA_CROSS`, `WIPE`, `TRANSFORM`, `SPEED`, `ADJUSTMENT`, `GLOW`, `GAUSSIAN_BLUR`, `COLORMIX`, `MULTICAM`) and bind validated input strips.
- Support adding, reordering, duplicating, and removing strip modifiers (`COLOR_BALANCE`, `CURVES`, `HUE_CORRECT`, `BRIGHT_CONTRAST`, `MASK`, `WHITE_BALANCE`, `TONEMAP`, `SOUND_EQUALIZER`, `COMPOSITOR`) with bounded parameters.
- Support automatic fade-in/fade-out (`fades_add`, `crossfade_sounds`) within bounded durations (`1..10000` frames).

#### Edge Cases
- Transition effect (`CROSS`, `WIPE`) invoked without two valid overlapping/adjacent input strips: raise `ValueError`.
- Strip modifier references a non-existent `CompositorNodeTree` or `Mask` data block: raise `ValueError`.
- Fade duration exceeds strip length or is non-positive: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseEffectRequestVO` (effect/modifier type, target strip names, fade duration, modifier parameters, node group/mask name) |
| **Output** | `SequenceMutationVO` reflecting created or updated effect/modifier |
| **Protocol** | `IVseEffectProtocol` |
| **Method** | `add_effect_strip`, `configure_strip_modifier`, `apply_fades` |
| **Event** | `vse.effect.configured` |
| **Error** | `ValueError` for missing input strip, unsupported effect/modifier, or invalid fade duration; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Two overlapping movie strips | Caller invokes `add_effect_strip` with `type="CROSS"` | Cross-dissolve effect strip is added and `changed=True` |
| Single movie strip | Caller invokes `apply_fades` with `duration=-5` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Effect and modifier configuration latency | <= 200ms |
| Invalid transition/fade rejection rate | 100% |

### FR-Vse-004: Retiming

**Description:** Configure non-linear strip retiming keys, speed segments, freeze frames, and speed transitions (`bpy.ops.sequencer.retiming_key_add`, `retiming_segment_speed_set`, `retiming_freeze_frame_add`, `retiming_transition_add`, `retiming_reset`).

#### Business Logic
- Validate target strip supports retiming (`MOVIE`, `IMAGE`, `SOUND`, `META`) before adding or modifying retiming keys.
- Enforce bounded speed multipliers (`0.01..100.0`) and finite frame positions within the strip's source range.
- Support inserting freeze frames (`retiming_freeze_frame_add`) and smooth speed ramps (`retiming_transition_add`) with validated frame durations.

#### Edge Cases
- Target strip does not exist or does not support retiming (e.g., `COLOR` strip): reject with `ValueError`.
- Speed multiplier is `<= 0` or `> 100.0`: reject with `ValueError`.
- Retiming key frame lies outside the strip's bounds: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseRetimingRequestVO` (strip name, operation, frame position, speed factor, freeze/transition duration) |
| **Output** | `SequenceMutationVO` reflecting updated retiming state |
| **Protocol** | `IVseRetimingProtocol` |
| **Method** | `configure_retiming` |
| **Event** | `vse.retiming.updated` |
| **Error** | `ValueError` for unsupported strip type, out-of-range speed/frame, or missing strip; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Movie strip spanning frames `1..100` | Caller invokes `configure_retiming` with `speed=2.0` on segment | Segment speed is set to `2.0x` and `changed=True` |
| Movie strip | Caller passes `speed=-1.0` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Retiming configuration latency | <= 200ms |
| Out-of-bounds speed rejection rate | 100% |

### FR-Vse-005: Text Strip

**Description:** Create and configure text overlay strips, typography, alignment, and subtitle exports (`bpy.ops.sequencer.text_strip_add`, `text_strip_style_preset_add`, `export_subtitles`).

#### Business Logic
- Create `TEXT` strips on validated channels (`1..128`) and frame ranges (`frame_end > frame_start`) with bounded text content (`<= 4096` chars).
- Configure typography (`font_size` in `4..1000`, `color`/`shadow_color`/`box_color` RGBA in `[0, 1]`, `location`, `align_x`, `align_y`, `wrap_width`).
- Support exporting scene text strips to subtitle files (`export_subtitles` `.srt` / `.vtt`) at validated workspace paths.

#### Edge Cases
- Text content exceeds `4096` characters or `font_size` is outside `4..1000`: reject with `ValueError`.
- RGBA color component outside `[0.0, 1.0]`: reject with `ValueError`.
- Subtitle export path points to a directory or outside permitted workspace: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseTextRequestVO` (strip name, text content, channel, frame start/end, font size, RGBA colors, alignment, subtitle output path) |
| **Output** | `SequenceMutationVO` reflecting created/updated text strip or exported subtitle path |
| **Protocol** | `IVseTextProtocol` |
| **Method** | `create_text_strip`, `configure_text_strip`, `export_subtitles` |
| **Event** | `vse.text.configured` |
| **Error** | `ValueError` for invalid font size/color, oversized text, or invalid export path; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active sequence editor | Caller invokes `create_text_strip` with `text="Scene 1"`, `font_size=64` | Text strip is created on target channel and `changed=True` |
| Active sequence editor | Caller passes `font_size=0` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Text strip configuration latency | <= 200ms |
| Color and font-size validation accuracy | 100% |

### FR-Vse-006: Proxy & Cache

**Description:** Configure VSE strip proxies, timecode indices, and sequencer cache/refresh settings (`bpy.ops.sequencer.enable_proxies`, `rebuild_proxy`, `refresh_all`, `reload`, `SequencerCacheOverlay`).

#### Business Logic
- Enable or disable proxy generation on validated `MOVIE` or `IMAGE` strips for bounded proxy sizes (`25`, `50`, `75`, `100`) and quality (`1..100`).
- Trigger proxy rebuilds (`rebuild_proxy`) and cache/strip reloads (`refresh_all`, `reload`) cleanly.
- Configure `SequencerToolSettings` / `SequenceEditor` cache options (`use_prefetch`, `use_cache_raw`, `use_cache_preprocessed`, `use_cache_composite`, `use_cache_final`) within bounded memory limits.

#### Edge Cases
- Proxy size is not in `{25, 50, 75, 100}` or quality is outside `1..100`: reject with `ValueError`.
- Target strip does not exist or does not support proxies (e.g., `SOUND` or `COLOR`): reject with `ValueError`.
- Proxy rebuild invoked when proxies are disabled on the strip: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseProxyRequestVO` (strip name, proxy sizes, quality, timecode mode, cache flags, rebuild flag) |
| **Output** | `SequenceMutationVO` reflecting proxy/cache state |
| **Protocol** | `IVseProxyProtocol` |
| **Method** | `configure_proxies`, `rebuild_proxies`, `refresh_sequencer` |
| **Event** | `vse.proxy.updated` |
| **Error** | `ValueError` for unsupported strip type, invalid proxy size/quality, or missing strip; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Movie strip in sequence editor | Caller invokes `configure_proxies` with `sizes=[25, 50]`, `quality=90` | Proxies are enabled on the strip and `changed=True` |
| Sound strip | Caller invokes `configure_proxies` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Proxy configuration latency | <= 250ms |
| Unsupported strip/size rejection rate | 100% |

### FR-Vse-007: Render

**Description:** Render the active VSE timeline to a validated output file path and frame range while preserving original scene render settings (`bpy.ops.render.render`, `bpy.ops.sequencer.rendersize`).

#### Business Logic
- Validate `output_path` is a non-directory file path (creating parent directories if permitted) and validate optional `frame_start`/`frame_end` (`-100000..100000`, `frame_end >= frame_start`).
- Save and restore `(scene.frame_start, scene.frame_end, scene.render.filepath)` in a `finally` block around `bpy.ops.render.render(animation=True, write_still=True)`.
- Support matching scene render resolution to the active strip (`bpy.ops.sequencer.rendersize`).

#### Edge Cases
- `output_path` points to an existing directory: reject with `ValueError`.
- `frame_end < frame_start` or frame outside `-100000..100000`: reject with `ValueError` before mutating scene settings.
- Render fails mid-execution: restore original scene frame range and filepath in `finally` and raise `RuntimeError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VseRenderRequestVO` (output path, optional frame start/end, match render size flag) |
| **Output** | `SequenceMutationVO` with resolved output path and rendered frame range |
| **Protocol** | `IVseRenderProtocol` |
| **Method** | `render`, `match_render_size` |
| **Event** | `vse.render.completed` |
| **Error** | `ValueError` for directory output path or invalid frame range; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Sequence editor with active strips | Caller invokes `render(output_path, frame_start=1, frame_end=24)` | Animation renders to `output_path`, original scene settings are restored, and `changed=True` |
| Any scene | Caller invokes `render` with `frame_start=50`, `frame_end=10` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Scene render-settings restoration accuracy | 100% |
| Invalid frame/path rejection rate | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `VseOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `inspect`, `create_strip`, `remove_strip`, `render`, `execute` |
| Request | `VseStripRequestVO`, `VseTimelineRequestVO`, `VseEffectRequestVO`, `VseRetimingRequestVO`, `VseTextRequestVO`, `VseProxyRequestVO`, `VseRenderRequestVO` |
| Response | `SequenceStateVO`, `SequenceMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
