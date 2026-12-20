# FRD — Render

## Feature Overview

The Render feature is the single authority for producing Blender images and configuring the optics, environment, and engine parameters that feed them, invoked by the Dispatcher and MCP/CLI surfaces through `RenderOrchestrator` and delegating execution to the Gateway. It captures interactive viewports, renders scenes to validated artifacts, configures active-camera optics, binds HDRI world lighting, and governs render settings, view layers, color management, bake, and Freestyle output—nine capability subsystems—without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Render-001: Viewport Capture

**Description:** Grab the interactive Blender viewport as an image or text overlay (`bpy.ops.render.opengl`, `bpy.ops.view3d.*`).

#### Business Logic
- Validate `output_path` through `IValidatePathProtocol` before writing; support `PNG`, `JPG`, `JPEG`, `BMP`, `WEBP`, and plain-text dump.
- Enforce bounded resolution (`resolution_x/y` `1..8192`) and `overwrite_policy` (`overwrite`, `reject`, `unique`).
- Support optional interactive viewport region (`region_name`) when available in `bpy.context.window_manager`.

#### Edge Cases
- `overwrite_policy="reject"` and target exists: raise `ValueError` naming the existing path.
- Unsupported image format or resolution outside `1..8192`: reject with `ValueError`.
- `output_path` is a directory or fails security validation: raise `RuntimeError`/`ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ViewportCaptureVO` (region, resolution, file format, output path, overwrite policy, include text overlay) |
| **Output** | `ViewportCaptureVO` with `success`, `artifact_path`, `message` |
| **Protocol** | `IRenderViewportCaptureProtocol` |
| **Method** | `capture_viewport` |
| **Event** | `render.viewport_captured` |
| **Error** | `ValueError` for out-of-bounds resolution or unsupported format; `RuntimeError` on security/gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Blender viewport at 1080p | Caller invokes `capture_viewport` with `file_format="PNG"` | PNG file lands at `output_path`, `success=True` |
| Existing file, `overwrite_policy="reject"` | Caller re-invokes `capture_viewport` | `success=False`, `error_summary` contains "reject" |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Viewport capture latency | <= 2s |
| Security-validation hit rate | 100% |

### FR-Render-002: Scene Render

**Description:** Produce a final render pass (still or animation) through the engine pipeline (`bpy.ops.render.render`, `RenderEngine`, `RenderSlot`, `RenderResult`, `RenderView`).

#### Business Logic
- Validate `render_engine` against `VALID_RENDER_ENGINES` (`CYCLES`, `BLENDER_EEVEE`, `BLENDER_EEVEE_NEXT`, `BLENDER_WORKBENCH`).
- Enforce bounded `resolution_x/y` (`1..8192`), `samples` (`1..1024`), `frame_start/end` (`1..10000`), and `overwrite_policy`.
- Route background renders (`background=True`) through `IJobCapacity`; on rejection return `success=False` with `error_summary` before executing Blender code.
- On completion, emit `SceneRenderCompletedEvent` with `artifact_path`, `render_time`, `final_resolution_x/y`, `engine_used`, and `denoising_applied`.

#### Edge Cases
- `samples > MAX_SAMPLES` or `frame_start > frame_end`: reject with `ValueError` before gateway call.
- Unsupported `render_engine` (e.g., `"OPAQUE"`): normalize to `CYCLES` and flag `engine_used` in the result.
- `overwrite_policy="unique"` with `999+` collisions: raise `ValueError` after bounded retry.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RenderSceneVO` (output path, engine, samples, resolution, frame range, denoiser, overwrite policy, background flag, correlation_id) |
| **Output** | `RenderSceneVO` with `success`, `artifact_path`, `render_time`, `engine_used`, `denoising_applied`, `message` |
| **Protocol** | `IRenderSceneImageProtocol` |
| **Method** | `render_scene` |
| **Event** | `SceneRenderCompletedEvent`, `SceneRenderFailedEvent` |
| **Error** | `RenderError` categories: `VALIDATION`, `SECURITY_VIOLATION`, `CAPACITY`, `RENDER_OUTPUT` |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Cycles scene, 4K, 128 samples | Caller invokes `render_scene(background=False)` | PNG/JPG lands at `output_path`, `success=True` |
| 2 active jobs, `background=True` | Caller invokes `render_scene` | `success=False`, `error_summary` contains `[CAPACITY]` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Background-render capacity accuracy | 100% |
| Engine normalization fallback rate | 100% on unsupported engine |

### FR-Render-003: Camera

**Description:** Configure the active scene camera's optics and depth-of-field state (`Camera`, `CameraDOFSettings`, `CameraStereoData`, `CameraBackgroundImage`, `bpy.ops.camera.*`).

#### Business Logic
- Resolve the scene's active camera by `name` (or fall back to `scene.camera` if not supplied).
- Enforce bounded `focal_length` (`4.0..200.0` mm), `sensor_width/height` (`4.0..100.0` mm), `shift_x/y` (`-10..10`), and `dof` settings (`use_dof`, `aperture_fstop` `1.0..128.0`).
- Support enabling/disabling `stereo_3d` with bounded `interocular_distance` and `eye_offset_scale`.
- On success emit `CameraConfiguredEvent` with `camera_ref`, `final_focal_length`, `active_status`, `depth_of_field_applied`.

#### Edge Cases
- Camera name resolves to a non-camera object: raise `ValueError` and return `success=False`.
- `focal_length` outside `4.0..200.0` or `aperture_fstop` outside `1.0..128.0`: reject with `ValueError`.
- Stereo parameters without valid camera base: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CameraConfigVO` (camera name, focal length, sensor fit, shift, DOF settings, stereo flags, correlation_id) |
| **Output** | `CameraConfigVO` with `success`, `resolved_camera_ref`, `final_focal_length`, `active_status`, `depth_of_field_applied` |
| **Protocol** | `IRenderCameraConfigProtocol` |
| **Method** | `configure_camera` |
| **Event** | `CameraConfiguredEvent` |
| **Error** | `RenderError` categories: `VALIDATION`, `CAMERA_SETUP` |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with camera `Cam_Main` | Caller invokes `configure_camera(focal_length=50, use_dof=True)` | `Cam_Main` becomes active, `final_focal_length=50`, `depth_of_field_applied=True` |
| No camera in scene, name omitted | Caller invokes `configure_camera` | `success=False`, `error_summary` contains `[CAMERA_SETUP]` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Camera resolution accuracy | 100% |
| Out-of-bounds optical rejection rate | 100% |

### FR-Render-004: World Environment

**Description:** Bind and tune a world-level HDRI environment as scene lighting (`World`, `WorldLighting`, `WorldMistSettings`).

#### Business Logic
- Validate `hdri_path` against local file access via `IValidatePathProtocol` (read-only) before mutating `World.node_tree`.
- Enforce bounded `strength` (`0.0..10.0`) and `rotation` (`0.0..359.9`, normalized modulo 360).
- Support `overwrite_policy` on the world's environment node: `overwrite` replaces, `reject` refuses when a node exists, `unique` generates a new named node.
- On success emit `HdriLightingConfiguredEvent` with `environment_ref`, `applied_strength`, `applied_rotation`.

#### Edge Cases
- `hdri_path` missing or fails security check: return `success=False` with `[SECURITY_VIOLATION]`.
- `strength < 0.0` or `> 10.0`: reject with `ValueError`.
- `overwrite_policy="reject"` and a default world node already exists: return `success=False` without mutating the scene.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `HdriConfigVO` (hdri path, strength, rotation, overwrite policy, correlation_id) |
| **Output** | `HdriConfigVO` with `success`, `environment_ref`, `applied_strength`, `applied_rotation` |
| **Protocol** | `IRenderHdriConfigProtocol` |
| **Method** | `configure_hdri` |
| **Event** | `HdriLightingConfiguredEvent` |
| **Error** | `RenderError` categories: `VALIDATION`, `SECURITY_VIOLATION`, `ENVIRONMENT_STATE` |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Valid HDRI `.exr` file on disk | Caller invokes `configure_hdri(strength=1.2, rotation=90)` | `environment_ref` resolves, `applied_strength=1.2` |
| Empty `hdri_path` | Caller invokes `configure_hdri` | `success=False`, `error_summary` contains `[VALIDATION]` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| HDRI file-validation accuracy | 100% |
| World-node overwrite policy compliance | 100% |

### FR-Render-005: Render Settings

**Description:** Configure the scene's render engine and output parameters (`RenderSettings`, `ImageFormatSettings`, `FFmpegSettings`, `SceneEEVEE`, `Stereo3dDisplay`, `bpy.ops.cycles.*`).

#### Business Logic
- Set bounded `render.resolution_x/y` (`1..8192`) and `render.resolution_percentage` (`5..100`).
- Configure output container (`render.image_settings.file_format`) among `PNG`, `JPEG`, `BMP`, `WEBP`, `TIFF`, `OPEN_EXR`, `JPEG_RLE`, `OPEN_DATA`, `FFMPEG`, and set `quality`/`color_mode` per format.
- Configure `FFmpegSettings` for video output: `ffmpeg_format` (`MPEG4`, `AVI`, `MKV`), `ffmpeg_audio_codec`, `ffmpeg_video_codec`, `gopsize`, `constant_rate_factor`.
- Toggle `SceneEEVEE` ray-tracing flags (`use_raytracing`, `use_shadows`, `taa_samples`, `taa_render_samples`).
- Set `Stereo3dDisplay` parameters for stereo renders.
- Apply `bpy.ops.cycles.*` preset operations (`cycles_integrator_preset_add`, `cycles_sampling_preset_add`, `cycles_performance_preset_add`, `cycles_viewport_sampling_preset_add`) with bounded preset names.

#### Edge Cases
- `resolution_x/y` outside `1..8192`: reject with `ValueError`.
- `ffmpeg_video_codec` supplied without `ffmpeg_format="FFMPEG"`: reject with `ValueError`.
- Unsupported `cycles` preset name: normalize to `"Default"` and flag `preset_normalized` in result.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `RenderSettingsVO` (engine, resolution, file format, quality, FFmpeg settings, EEVEE ray-tracing flags, stereo flags, cycles preset) |
| **Output** | `RenderSettingsVO` with `success`, `applied_resolution`, `applied_format`, `preset_normalized`, `message` |
| **Protocol** | `IRenderSettingsProtocol` |
| **Method** | `configure_render_settings` |
| **Event** | `render.settings_configured` |
| **Error** | `ValueError` for out-of-bounds or mismatched codec settings; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Cycles scene, 4K, PNG output | Caller invokes `configure_render_settings(file_format="PNG", resolution=4096)` | `scene.render.image_settings.file_format == "PNG"`, `applied_resolution=4096` |
| FFmpeg container, no codec | Caller invokes `configure_render_settings(ffmpeg_format="FFMPEG", ffmpeg_video_codec=None)` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Settings-application latency | <= 2s |
| Unsupported-preset normalization rate | 100% |

### FR-Render-006: View Layer

**Description:** Create and manage per-view-layer render passes and layer-level EEVEE behavior (`ViewLayer`, `ViewLayerEEVEE`, `RenderLayer`, `RenderPass`, `RenderPasses`, `VIEWLAYER_UL_aov`).

#### Business Logic
- Validate `view_layer_name` and create missing `Scene.view_layers` entries idempotently.
- Toggle `RenderPass`/`RenderPasses` entries on `ViewLayer` by name (`COMBINED`, `AO`, `POSITION`, `NORMAL`, `VECTOR`, `CYN`, `MIST`, `OBJECT_INDEX`, `MATERIAL_INDEX`, `EMIT`, `Z`).
- Configure `ViewLayerEEVEE` flags: `use_raytraced_shadows`, `use_raytraced_motion_blur`, `use_fast_gi`, `fast_gi_mode`, `light_sampling_mode`.
- Support per-layer `exposure` (`-10.0..10.0`) and `look` (`None` or preset string `<= 64` chars).

#### Edge Cases
- `view_layer_name` exceeds `64` chars or duplicate name: reject with `ValueError`.
- Unsupported `RenderPass` name (e.g., `COMBINED` on a workbench scene): reject with `ValueError`.
- `exposure` outside `-10.0..10.0`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ViewLayerVO` (layer name, pass names to toggle, EEVEE flags, exposure, look, correlation_id) |
| **Output** | `ViewLayerVO` with `success`, `resolved_layer_ref`, `applied_passes`, `message` |
| **Protocol** | `IRenderViewLayerProtocol` |
| **Method** | `configure_view_layer` |
| **Event** | `render.view_layer_configured` |
| **Error** | `ValueError` for unsupported pass, out-of-bounds exposure, or duplicate layer; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| EEVEE scene with layer `Base` | Caller invokes `configure_view_layer(passes=["COMBINED", "AO"], exposure=0.5)` | `COMBINED` and `AO` passes enabled, `exposure=0.5` |
| Workbench scene | Caller requests `pass="NORMAL"` on layer `Base` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Pass toggling accuracy | 100% |
| Out-of-bounds exposure rejection rate | 100% |

### FR-Render-007: Color Management

**Description:** Configure scene color-management pipeline: view transform, display settings, input colorspace, and sequencer colorspace (`ColorManagedViewSettings`, `ColorManagedDisplaySettings`, `ColorManagedInputColorspaceSettings`, `ColorManagedSequencerColorspaceSettings`).

#### Business Logic
- Validate `view_transform` against `VALID_VIEW_TRANSFORMS` (`Standard`, `Filmic`, `AgX`, `AgX - Punchy`, `AgX - Mid-Contrast`, `AgX - Low-Contrast`, `Filmic - Medium High Contrast`, `Raw`, `None`).
- Validate `look` (`None` or preset string `<= 64` chars).
- Configure `display_settings` (`display_device`, `display_colorspace`, `display_aspect`).
- Configure `input_colorspace_settings` for `EXR`/`OpenEXR` linear and `sRGB` paths.
- Configure `sequencer_colorspace_settings` for VSE strip compositing.

#### Edge Cases
- Unsupported `view_transform`: reject with `ValueError` listing valid values.
- `display_device` not present on the running host: reject with `ValueError`.
- `look` longer than `64` chars or non-`None` value not in the engine's look set: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ColorManagementVO` (view transform, look, display device/colorspace, input colorspace, sequencer colorspace, correlation_id) |
| **Output** | `ColorManagementVO` with `success`, `applied_view_transform`, `applied_look`, `message` |
| **Protocol** | `IRenderColorManagementProtocol` |
| **Method** | `configure_color_management` |
| **Event** | `render.color_management_configured` |
| **Error** | `ValueError` for unsupported view transform/look/device; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| EEVEE scene | Caller invokes `configure_color_management(view_transform="AgX", look="AgX - Base Contrast")` | `view_transform="AgX"`, `look` applied |
| Any scene | Caller passes `view_transform="UNKNOWN"` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| View-transform validation accuracy | 100% |
| Look/device mismatch rejection rate | 100% |

### FR-Render-008: Bake

**Description:** Bake selected objects into textures via `bpy.ops.object.bake` (`BakeSettings`).

#### Business Logic
- Validate target objects (`list` of `Object` refs) and `bake_type` against `VALID_BAKE_TYPES` (`COMBINED`, `AO`, `COMBINED`, `EMIT`, `SPECULAR`, `NORMAL`, `TANGENT`, `UV`, `MASK`, `MULTIPLY`, `LIGHT_TEXTURE`, `UV_ISLAND_MARGIN`).
- Enforce bounded `margin` (`0..100` px), `use_selected_to_active` flag, and `bake_margin` in `0..100`.
- Validate target `Image` data block resolution (`1..8192`) and color mode (`'BYTE'`, `'FLOAT'`, `'16BIT'`).
- Run `bpy.ops.object.bake(type=bake_type)` on selected objects and mark target image as dirty (`image.update()`).

#### Edge Cases
- Empty target list or target not an object: raise `ValueError`.
- `bake_type` unsupported: reject with `ValueError`.
- Bake margin outside `0..100`: reject with `ValueError`.
- Target image not selected/active: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `BakeVO` (target objects, bake type, margin, image name, use selected-to-active, correlation_id) |
| **Output** | `BakeVO` with `success`, `baked_image_ref`, `message` |
| **Protocol** | `IRenderBakeProtocol` |
| **Method** | `bake_objects` |
| **Event** | `render.bake_completed` |
| **Error** | `ValueError` for invalid target/type/margin; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with UV-mapped mesh + active image | Caller invokes `bake_objects(bake_type="COMBINED")` | Target image is marked dirty, `baked_image_ref` resolves |
| No target selected | Caller invokes `bake_objects` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Bake operation latency | <= 60s |
| Target/type validation accuracy | 100% |

### FR-Render-009: Freestyle

**Description:** Configure Freestyle line-art output modules and line styles on a view layer (`FreestyleSettings`, `FreestyleLineSet`, `FreestyleLineStyle`, `FreestyleModules`).

#### Business Logic
- Validate `view_layer_name` and toggle `view_layer.use_freestyle`.
- Configure bounded `freestyle.linestyle` parameters: `line_width` (`0.01..10.0`), `color` (RGBA `0..1`), `stroke_length` (`0.0..100.0`).
- Toggle `FreestyleModules` by name (`LINES`, `OUTLINE`, `SILHOUETTE`, `BORDERS`, `CREASE`, `MATERIAL`, `SHADOW`, `DEPTH`, `HOLES`).
- Support per-module `enabled` flags and bounded `module_visibility` (`1.0..100.0`).

#### Edge Cases
- `view_layer_name` missing: raise `ValueError`.
- `line_width` outside `0.01..10.0` or `color` component outside `0..1`: reject with `ValueError`.
- Unsupported module name (e.g., `GLOW`): reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `FreestyleVO` (view layer name, module toggles, line style parameters, correlation_id) |
| **Output** | `FreestyleVO` with `success`, `applied_modules`, `message` |
| **Protocol** | `IRenderFreestyleProtocol` |
| **Method** | `configure_freestyle` |
| **Event** | `render.freestyle_configured` |
| **Error** | `ValueError` for unsupported module or out-of-bounds line style; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| EEVEE scene with Freestyle-enabled layer | Caller invokes `configure_freestyle(modules=["LINES","SILHOUETTE"], line_width=2.0)` | `LINES` and `SILHOUETTE` enabled, `line_width=2.0` |
| Any scene | Caller passes `module="GLOW"` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Module-toggle accuracy | 100% |
| Out-of-bounds line-style rejection rate | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `RenderOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `capture_viewport`, `render_scene`, `configure_camera`, `configure_hdri`, `configure_render_settings`, `configure_view_layer`, `configure_color_management`, `bake_objects`, `configure_freestyle` |
| Request | `ViewportCaptureVO`, `RenderSceneVO`, `CameraConfigVO`, `HdriConfigVO`, `RenderSettingsVO`, `ViewLayerVO`, `ColorManagementVO`, `BakeVO`, `FreestyleVO` |
| Response | `ViewportCaptureVO`, `RenderSceneVO`, `CameraConfigVO`, `HdriConfigVO`, `RenderSettingsVO`, `ViewLayerVO`, `ColorManagementVO`, `BakeVO`, `FreestyleVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
