# BACKLOG — render

## Progress Overview

Progress tracking for the render module. Entries mirror the nine domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Render-001: Viewport Capture

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `RenderViewportCaptureExecutor.capture_viewport` (resolution, file format, overwrite policy, text overlay) implemented in `modules/render/src/capabilities_render_viewport_capture_executor.py` |
| In Progress | None |
| Risk | `RenderOrchestrator` currently injects four protocol seams until all nine subsystems are implemented |
| Updated | 2026-12-20 |

### FR-Render-002: Scene Render

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `RenderSceneImageExecutor.render_scene` (engine, samples, resolution, frame range, denoiser, overwrite policy, background capacity via `IJobCapacity`) implemented in `modules/render/src/capabilities_render_scene_image_executor.py` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Render-003: Camera

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `RenderCameraConfigExecutor.configure_camera` (focal length, sensor, shift, DOF, stereo) implemented in `modules/render/src/capabilities_render_camera_config_executor.py` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Render-004: World Environment

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `RenderHdriConfigExecutor.configure_hdri` (strength, rotation, overwrite policy, world node creation) implemented in `modules/render/src/capabilities_render_hdri_config_executor.py` |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Render-005: Render Settings

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `IRenderSettingsProtocol` implementation yet; FFmpeg, EEVEE ray-tracing, and Cycles preset configuration pending |
| Updated | 2026-12-20 |

### FR-Render-006: View Layer

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `IRenderViewLayerProtocol` implementation yet; render-pass toggling and layer-level EEVEE flags pending |
| Updated | 2026-12-20 |

### FR-Render-007: Color Management

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `IRenderColorManagementProtocol` implementation yet; view transform, look, and display device configuration pending |
| Updated | 2026-12-20 |

### FR-Render-008: Bake

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `IRenderBakeProtocol` implementation yet; `bpy.ops.object.bake` and `BakeSettings` configuration pending |
| Updated | 2026-12-20 |

### FR-Render-009: Freestyle

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `IRenderFreestyleProtocol` implementation yet; module toggling and line-style configuration pending |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
