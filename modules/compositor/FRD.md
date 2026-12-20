# FRD — Compositor

## Feature Overview

The Compositor feature sits in the Blender post-processing domain, invoked by the Dispatcher and MCP/CLI surfaces through `CompositorOrchestrator` and delegating Blender execution to the Gateway. It provides bounded, structured node-graph, mask, output, routing, and scene compositor effect operations across eight capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Compositor-001: Input

**Description:** Create, inspect, and configure compositor input source nodes and metadata readers in the active scene node tree (`CompositorNodeRLayers`, `CompositorNodeImage`, `CompositorNodeMovieClip`, `CompositorNodeRGB`, `CompositorNodeBlankImage`, `CompositorNodeBokehImage`, `CompositorNodeMask`, `CompositorNodeTime`, `CompositorNodeSceneTime`, `CompositorNodeImageInfo`, `CompositorNodeImageCoordinates`, `CompositorNodeSequencerStripInfo`, `CompositorNodeStringToImage`).

#### Business Logic
- Validate that the requested input node type belongs to the bounded compositor input node allowlist before creating or mutating any node.
- Resolve external image, movie clip, or mask references against loaded Blender data blocks or validated file paths before binding them to the node.
- Enforce bounded limits on node inspection and metadata queries so large node graphs cannot exhaust response budgets.

#### Edge Cases
- External image or movie clip path does not exist or cannot be decoded: reject with a structured validation error before mutating the node tree.
- Active scene has `use_nodes` disabled when inspecting or adding an input node: enable `use_nodes` on mutation or return an empty node list with `use_nodes=False` on inspection.
- Referenced `Mask` or `Image` data block is missing: raise a not-found error identifying the missing data block name.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorInputRequestVO` (node type, optional node name, asset path or data-block name, frame/time parameters) |
| **Output** | `CompositorMutationVO` or `CompositorGraphVO` containing resolved node name, sockets, and metadata |
| **Protocol** | `ICompositorInputProtocol` |
| **Method** | `create_input_node`, `configure_input_node`, `inspect_input_metadata` |
| **Event** | `compositor.input.configured` |
| **Error** | `ValueError` for unsupported node type or invalid path; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with compositor disabled | Caller requests `CompositorNodeImage` with a valid PNG path | Scene `use_nodes` is enabled, image node is created, and `CompositorMutationVO(changed=True)` is returned |
| Scene with existing `CompositorNodeImageInfo` | Caller inspects input metadata | Node resolution, color space, and socket names are returned in `CompositorGraphVO` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Input node creation and metadata latency | <= 250ms |
| Input allowlist validation accuracy | 100% |

### FR-Compositor-002: Output

**Description:** Create and configure compositor output destinations and viewport preview nodes (`CompositorNodeOutputFile`, `NodeCompositorFileOutputItem`, `CompositorNodeViewer`, and `RenderSettings.use_compositor_frames_cache`).

#### Business Logic
- Validate output directory paths, file format (`PNG`, `OPEN_EXR`, `OPEN_EXR_MULTILAYER`, `FFMPEG`, `JPEG`), and color mode against allowed Blender render output formats.
- Support multi-item output configuration via `NodeCompositorFileOutputItem` so a single render pipeline can emit multiple passes or formats.
- Allow toggling `use_compositor_frames_cache` and binding `CompositorNodeViewer` for interactive viewport inspection without full disk rendering.

#### Edge Cases
- Target output directory is outside the permitted workspace or non-writable: reject with a path validation error.
- `CompositorNodeOutputFile` has no active file output items when configuring format: initialize a default item or return an explicit item-index error.
- Multiple `CompositorNodeViewer` nodes exist in the tree: target the requested node by name and set it active.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorOutputRequestVO` (output node type, base path, file format, color mode, item definitions, cache flag) |
| **Output** | `CompositorMutationVO` with resolved output path, active format, and item count |
| **Protocol** | `ICompositorOutputProtocol` |
| **Method** | `configure_output_file`, `configure_viewer`, `set_frames_cache` |
| **Event** | `compositor.output.configured` |
| **Error** | `ValueError` for unsupported format or invalid output path; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active compositor tree | Caller configures `CompositorNodeOutputFile` with `OPEN_EXR_MULTILAYER` and two `NodeCompositorFileOutputItem` entries | Node is created with both output items configured and `changed=True` |
| Active compositor tree | Caller attaches `CompositorNodeViewer` to an effect output | Viewer node is linked and marked active for preview |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Output node configuration latency | <= 250ms |
| Output path/format validation coverage | 100% |

### FR-Compositor-003: Color

**Description:** Create and configure color grading, tone mapping, color space conversion, channel split/combine, and alpha compositing nodes (`CompositorNodeBrightContrast`, `CompositorNodeColorBalance`, `CompositorNodeColorCorrection`, `CompositorNodeCurveRGB`, `CompositorNodeExposure`, `CompositorNodeGamma`, `CompositorNodeHueCorrect`, `CompositorNodeHueSat`, `CompositorNodeInvert`, `CompositorNodeLevels`, `CompositorNodePosterize`, `CompositorNodeRGBToBW`, `CompositorNodeTonemap`, `CompositorNodeConvertColorSpace`, `CompositorNodeConvertToDisplay`, `CompositorNodeCombineColor`, `CompositorNodeSeparateColor`, `CompositorNodeAlphaOver`, `CompositorNodeZcombine`, `CompositorNodeSetAlpha`, `CompositorNodePremulKey`).

#### Business Logic
- Validate color node type against the color subsystem allowlist and clamp numeric parameters (exposure, gamma, contrast, factor) to safe finite ranges.
- Validate color space identifiers (`from_interop_id`, `to_interop_id`, `color_mode`) against Blender's supported OpenColorIO and channel modes.
- Support both per-node creation and parameter updates without breaking existing upstream/downstream socket links.

#### Edge Cases
- Non-finite (`NaN` or `inf`) numeric grading value supplied: reject immediately with `ValueError`.
- Unknown color space name passed to `CompositorNodeConvertColorSpace`: raise a validation error before executing in Blender.
- `CompositorNodeAlphaOver` or `CompositorNodeZcombine` receives mismatched socket names: report the exact missing socket name.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorColorRequestVO` (color node type, node name, grading parameters, color space IDs, alpha/premul mode) |
| **Output** | `CompositorMutationVO` reflecting created or updated color node state |
| **Protocol** | `ICompositorColorProtocol` |
| **Method** | `create_color_node`, `configure_color_node` |
| **Event** | `compositor.color.configured` |
| **Error** | `ValueError` for unsupported color node, non-finite parameter, or unknown color space; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active compositor tree | Caller creates `CompositorNodeColorBalance` and sets lift/gamma/gain | Node is created with finite RGB tuples applied and `changed=True` |
| Active compositor tree | Caller passes `NaN` exposure to `CompositorNodeExposure` | Operation fails with `ValueError` and leaves node tree untouched |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Color node mutation latency | <= 200ms |
| Non-finite parameter rejection rate | 100% |

### FR-Compositor-004: FX

**Description:** Create and configure post-processing filter, blur, glare, denoise, and stylization nodes (`CompositorNodeAntiAliasing`, `CompositorNodeBilateralblur`, `CompositorNodeBlur`, `CompositorNodeBokehBlur`, `CompositorNodeDBlur`, `CompositorNodeDefocus`, `CompositorNodeDenoise`, `CompositorNodeDespeckle`, `CompositorNodeDilateErode`, `CompositorNodeFilter`, `CompositorNodeGlare`, `CompositorNodeInpaint`, `CompositorNodeKuwahara`, `CompositorNodeNormalize`, `CompositorNodePixelate`, `CompositorNodeVecBlur`, `CompositorNodeConvolve`).

#### Business Logic
- Validate filter/FX node types against the FX allowlist and enforce bounded kernel/radius/iteration limits to prevent GPU/CPU hangs during preview or render.
- Support preset configuration for common post-FX modes (such as `CompositorNodeGlare` `FOG_GLOW`/`STREAKS`, `CompositorNodeBlur` filter type, `CompositorNodeDefocus` `f_stop`/`z_scale`).
- Preserve existing links when updating FX node parameters in place.

#### Edge Cases
- Blur radius or iteration count exceeds safe upper bound: clamp or reject with `ValueError`.
- `CompositorNodeVecBlur` or `CompositorNodeDefocus` used without a Z/Speed pass connected: allow node creation and emit a warning message in `CompositorMutationVO`.
- Unsupported `glare_type` or `quality` enum value: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorFxRequestVO` (FX node type, node name, radius/size, iterations, quality/mode enums) |
| **Output** | `CompositorMutationVO` with applied FX parameters and optional pass warning |
| **Protocol** | `ICompositorFxProtocol` |
| **Method** | `create_fx_node`, `configure_fx_node` |
| **Event** | `compositor.fx.configured` |
| **Error** | `ValueError` for out-of-range kernel/radius or invalid enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active compositor tree | Caller creates `CompositorNodeGlare` with `glare_type="FOG_GLOW"` and threshold `1.0` | Glare node is created with `FOG_GLOW` configured and `changed=True` |
| Active compositor tree | Caller requests `CompositorNodeBlur` with negative size | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| FX node configuration latency | <= 200ms |
| Out-of-bounds kernel rejection rate | 100% |

### FR-Compositor-005: Mask

**Description:** Create and manage `bpy.data.masks` data blocks (`Mask`, `MaskLayer`, `MaskSpline`) and configure compositor matte, keying, and Cryptomatte nodes (`CompositorNodeBoxMask`, `CompositorNodeEllipseMask`, `CompositorNodeDoubleEdgeMask`, `CompositorNodeIDMask`, `CompositorNodeMaskToSDF`, `CompositorNodeCryptomatte`, `CompositorNodeCryptomatteV2`, `CompositorNodeKeying`, `CompositorNodeKeyingScreen`, `CompositorNodeChannelMatte`, `CompositorNodeChromaMatte`, `CompositorNodeColorMatte`, `CompositorNodeColorSpill`, `CompositorNodeDiffMatte`, `CompositorNodeDistanceMatte`, `CompositorNodeLumaMatte`).

#### Business Logic
- Validate mask and matte node types against the mask/keying allowlist.
- Support creating `Mask` data blocks in `bpy.data.masks` with named `MaskLayer` and `MaskSpline` control points bounded to normalized `[0, 1]` coordinates.
- Configure `CompositorNodeCryptomatteV2` (`layer`, `view`, `matte_id`) and keying nodes (`CompositorNodeKeying`, `CompositorNodeChromaMatte`) with validated thresholds and matte IDs.

#### Edge Cases
- Spline control point list is empty or exceeds maximum point count: reject with `ValueError`.
- `CompositorNodeIDMask` index is negative: reject with `ValueError`.
- Referenced `Mask` data block does not exist when binding to `CompositorNodeMask`: raise `ValueError` naming the missing mask.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorMaskRequestVO` (mask/matte node type, mask name, spline points, keying thresholds, cryptomatte matte IDs) |
| **Output** | `CompositorMutationVO` with created mask/node name and spline/matte count |
| **Protocol** | `ICompositorMaskProtocol` |
| **Method** | `create_mask_data`, `create_matte_node`, `configure_matte_node` |
| **Event** | `compositor.mask.configured` |
| **Error** | `ValueError` for invalid spline points, negative ID, or unsupported matte node; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty mask collection | Caller creates a `Mask` with 4 normalized spline points and binds it | `Mask` data block and spline are created in `bpy.data.masks` and `changed=True` |
| Active compositor tree | Caller configures `CompositorNodeCryptomatteV2` with `matte_id` | Matte IDs are applied and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mask and matte node mutation latency | <= 250ms |
| Invalid spline/threshold rejection rate | 100% |

### FR-Compositor-006: Transform

**Description:** Create and configure spatial distortion, transform, crop, lens distortion, and motion-tracking nodes (`CompositorNodeTransform`, `CompositorNodeTranslate`, `CompositorNodeRotate`, `CompositorNodeScale`, `CompositorNodeFlip`, `CompositorNodeCrop`, `CompositorNodeDisplace`, `CompositorNodeLensdist`, `CompositorNodeMovieDistortion`, `CompositorNodeCornerPin`, `CompositorNodePlaneTrackDeform`, `CompositorNodeStabilize`, `CompositorNodeMapUV`, `CompositorNodeRelativeToPixel`).

#### Business Logic
- Validate transform/distort node types against the transform allowlist and verify numeric parameters (translation, rotation angle, scale, crop bounds, distortion coefficients) are finite.
- Validate filter/interpolation modes (`NEAREST`, `BILINEAR`, `BICUBIC`) and `CompositorNodeRelativeToPixel` `data_type`/`reference_dimension`.
- Verify referenced `MovieClip` and `plane_track_name` exist before binding `CompositorNodePlaneTrackDeform` or `CompositorNodeStabilize`.

#### Edge Cases
- Crop rectangle has `min_x >= max_x` or `min_y >= max_y`: reject with `ValueError`.
- Referenced `plane_track_name` or `MovieClip` is missing: raise `ValueError` identifying the missing tracking target.
- Zero scale factor supplied where division-by-zero distortion could occur: reject or clamp with an explicit error.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorTransformRequestVO` (transform node type, node name, offset/angle/scale, crop bounds, clip/track names) |
| **Output** | `CompositorMutationVO` reflecting applied transform or tracking configuration |
| **Protocol** | `ICompositorTransformProtocol` |
| **Method** | `create_transform_node`, `configure_transform_node` |
| **Event** | `compositor.transform.configured` |
| **Error** | `ValueError` for invalid crop bounds, missing clip/track, or non-finite transform values; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active compositor tree | Caller creates `CompositorNodeTransform` with offset `(10.0, -5.0)` and scale `1.2` | Node is created with transform inputs set and `changed=True` |
| Active compositor tree | Caller configures `CompositorNodeCrop` with `min_x > max_x` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Transform node mutation latency | <= 200ms |
| Bounds and tracking target validation accuracy | 100% |

### FR-Compositor-007: Graph

**Description:** Manage the compositor node graph lifecycle, socket linking, node groups, and scene compositor effects (`CompositorNodeTree`, `Scene.compositor_effects`, `CompositorNodeGroup`, `CompositorNodeCustomGroup`).

#### Business Logic
- Inspect the active `CompositorNodeTree` (`nodes` and `links` within bounded `limit` `1..1000`), toggle `scene.use_nodes`, and create or remove links between validated node sockets without duplicating identical links.
- Manage the `Scene.compositor_effects` stack (`add`, `duplicate`, `remove`, `set_active`, `move_to_index`) and `CompositorNodeTree` group reuse (`allow_usage_in_scene_compositor_effect`).
- Instantiate and bind `CompositorNodeGroup` and `CompositorNodeCustomGroup` referencing validated `CompositorNodeTree` data blocks.

#### Edge Cases
- Source or target node/socket does not exist when linking: raise `ValueError` identifying the missing node or socket.
- Link between the exact same source socket and target socket already exists: return `CompositorMutationVO(changed=False)` idempotently.
- `limit` outside `1..1000` on graph inspection: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorGraphRequestVO` (graph inspection limit, `use_nodes` flag, link endpoints, effect stack operation, node group name) |
| **Output** | `CompositorGraphVO` or `CompositorMutationVO` with updated graph/effect state |
| **Protocol** | `ICompositorGraphProtocol` |
| **Method** | `inspect_nodes`, `configure`, `set_link`, `manage_compositor_effect`, `instantiate_node_group` |
| **Event** | `compositor.graph.mutated` |
| **Error** | `ValueError` for invalid limit, missing node/socket, or unsupported effect operation; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active compositor tree with two nodes | Caller invokes `set_link` between valid output and input sockets | Link is created and `CompositorMutationVO(changed=True)` is returned; repeating returns `changed=False` |
| Scene with compositor disabled | Caller invokes `inspect_nodes(limit=50)` | Returns `CompositorGraphVO(use_nodes=False, nodes=(), links=())` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Graph inspection and link mutation latency | <= 200ms |
| Idempotent link deduplication accuracy | 100% |

### FR-Compositor-008: Routing

**Description:** Create and configure compositor flow-control, view-switching, and vector/tracking data routing nodes (`CompositorNodeSwitch`, `CompositorNodeSplit`, `CompositorNodeSwitchView`, `CompositorNodeNormal`, `CompositorNodeTrackPos`).

#### Business Logic
- Validate routing node types against the routing subsystem allowlist before creation.
- Configure `CompositorNodeSwitch` (`check`), `CompositorNodeSplit` (`axis`, `factor` in `[0, 1]`), and `CompositorNodeSwitchView` view selection against existing scene render views.
- Validate `MovieClip` and track references before configuring `CompositorNodeTrackPos` and normalize `CompositorNodeNormal` direction vectors.

#### Edge Cases
- `CompositorNodeSplit` factor is outside `[0, 1]` or axis is invalid: reject with `ValueError`.
- Referenced `MovieClip` or track name for `CompositorNodeTrackPos` does not exist: raise `ValueError` naming the missing tracking target.
- Zero-length normal vector supplied to `CompositorNodeNormal`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CompositorRoutingRequestVO` (routing node type, node name, switch/split parameters, view name, normal vector, clip/track name) |
| **Output** | `CompositorMutationVO` reflecting created or updated routing node state |
| **Protocol** | `ICompositorRoutingProtocol` |
| **Method** | `create_routing_node`, `configure_routing_node` |
| **Event** | `compositor.routing.configured` |
| **Error** | `ValueError` for unsupported routing node, out-of-range split factor, or missing track/view; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active compositor tree | Caller creates `CompositorNodeSplit` with `axis="X"` and `factor=0.5` | Split node is created and configured for A/B comparison with `changed=True` |
| Active compositor tree | Caller sets `CompositorNodeSplit` factor to `1.5` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Routing node mutation latency | <= 200ms |
| Routing parameter validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `CompositorOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `inspect_nodes`, `configure`, `create_node`, `set_link`, `execute` |
| Request | `CompositorInputRequestVO`, `CompositorOutputRequestVO`, `CompositorColorRequestVO`, `CompositorFxRequestVO`, `CompositorMaskRequestVO`, `CompositorTransformRequestVO`, `CompositorGraphRequestVO`, `CompositorRoutingRequestVO` |
| Response | `CompositorGraphVO`, `CompositorMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
