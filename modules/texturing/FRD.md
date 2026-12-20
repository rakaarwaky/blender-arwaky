# FRD — Texturing

## Feature Overview

The Texturing feature sits in the surface-painting and image-map stage of the animation pipeline, covering image data-block management, 3D texture painting, vertex color painting, weight painting, procedural texture node trees, and UDIM/render-slot management (`Image`, `ImagePaint`, `Texture`, `TextureNodeTree`, `bpy.ops.image.*`, `bpy.ops.paint.*`). It operates through `TexturingOrchestrator` without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Texturing-001: Image Management

**Description:** Create, load, reload, resize, flip, and invert image data-blocks (`Image`, `ImageFormatSettings`, `bpy.ops.image.new`, `open`, `reload`, `resize`, `flip`, `invert`).

#### Business Logic
- Validate external file paths through `IValidatePathProtocol` before calling `image.open` or `image.replace`.
- Enforce bounded image dimensions (`1..16384` px) and valid `color_space` (`sRGB`, `Non-Color`, `Linear`, `Raw`) when creating or resizing `bpy.data.images`.
- Support reloading, flipping, and inverting image channels safely.

#### Edge Cases
- Dimensions outside `1..16384` px: reject with `ValueError`.
- Image file path fails security validation or does not exist: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ImageManagementRequestVO` (name, filepath, width, height, color space, operation) |
| **Output** | `ImageStateVO` with name, resolution, channels, and `changed` flag |
| **Protocol** | `ITexturingImageProtocol` |
| **Method** | `create_image`, `open_image`, `resize_image`, `reload_image`, `transform_image` |
| **Event** | `texturing.image.updated` |
| **Error** | `ValueError` for invalid dimensions, color space, or path; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty image list | Caller invokes `create_image("Albedo", width=2048, height=2048)` | `Albedo` image created at `2048x2048` |
| Any session | Caller passes `width=32768` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Image mutation latency | <= 300ms |
| Dimension bounds rejection rate | 100% |

### FR-Texturing-002: Texture Paint

**Description:** Configure Texture Paint mode, paint slots, brush strokes, and view-projected painting (`ImagePaint`, `bpy.ops.paint.texture_paint_toggle`, `add_texture_paint_slot`, `image_paint`, `project_image`, `sample_color`).

#### Business Logic
- Validate target `MESH` object and paint slot type (`BASE_COLOR`, `SPECULAR`, `ROUGHNESS`, `METALLIC`, `NORMAL`, `BUMP`, `EMISSION`) before adding texture paint slots.
- Enforce bounded brush stroke points (`<= 1000` points) and finite color RGBA (`0.0..1.0`).

#### Edge Cases
- Target object is not a `MESH`: raise `ValueError`.
- Unsupported paint slot type or out-of-range RGBA channel: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `TexturePaintRequestVO` (object name, slot type, image width/height, color, stroke points) |
| **Output** | `TexturingMutationVO` with slot and image reference |
| **Protocol** | `ITexturingPaintProtocol` |
| **Method** | `add_paint_slot`, `apply_texture_paint`, `project_image_paint` |
| **Event** | `texturing.paint.applied` |
| **Error** | `ValueError` for non-mesh object or invalid slot/color; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Character` with material | Caller invokes `add_paint_slot("Character", slot_type="BASE_COLOR")` | Base color texture slot added and linked |
| Mesh `Character` | Caller passes `color=(2.0, 0.0, 0.0, 1.0)` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Paint slot creation latency | <= 250ms |
| Color/slot validation accuracy | 100% |

### FR-Texturing-003: Vertex Paint

**Description:** Paint, fill, adjust, and derive vertex color attributes (`bpy.ops.paint.vertex_paint_toggle`, `vertex_paint`, `vertex_color_set`, `vertex_color_smooth`, `vertex_color_dirt`, `vertex_color_levels`, `vertex_color_hsv`).

#### Business Logic
- Validate target `MESH` object and color attribute layer (`1..128` chars).
- Support `vertex_color_set`, `vertex_color_smooth`, `vertex_color_dirt` (bounded `blur_strength` `0.0..1.0`, `dirt_angle` `0.0..180.0`), and HSV/levels adjustments.

#### Edge Cases
- Target object is not a `MESH`: raise `ValueError`.
- `dirt_angle` outside `0.0..180.0` or `blur_strength` outside `0.0..1.0`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VertexPaintRequestVO` (object name, layer name, operation, color, blur strength, dirt angle) |
| **Output** | `TexturingMutationVO` with `changed` flag |
| **Protocol** | `ITexturingVertexPaintProtocol` |
| **Method** | `set_vertex_color`, `smooth_vertex_color`, `bake_vertex_dirt`, `adjust_vertex_color` |
| **Event** | `texturing.vertex_paint.updated` |
| **Error** | `ValueError` for invalid bounds or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Rock` | Caller invokes `bake_vertex_dirt("Rock", blur_strength=0.5)` | Cavity vertex color dirt baked |
| Mesh `Rock` | Caller passes `dirt_angle=250.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Vertex paint latency | <= 300ms |
| Parameter validation accuracy | 100% |

### FR-Texturing-004: Weight Paint

**Description:** Paint, normalize, gradient-fill, and bone-generate vertex weights (`bpy.ops.paint.weight_paint_toggle`, `weight_from_bones`, `weight_gradient`, `weight_set`, `weight_sample`).

#### Business Logic
- Validate target `MESH` object and `VertexGroup` name (`1..128` chars).
- Enforce bounded `weight` (`0.0..1.0`) and valid gradient/bone assignment modes (`AUTOMATIC`, `ENVELOPES`).

#### Edge Cases
- `weight` outside `0.0..1.0`: reject with `ValueError`.
- Target vertex group does not exist when required: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `WeightPaintRequestVO` (object name, vertex group, weight, operation, gradient points, mode) |
| **Output** | `TexturingMutationVO` with `changed` flag |
| **Protocol** | `ITexturingWeightPaintProtocol` |
| **Method** | `set_weight`, `apply_weight_gradient`, `assign_weights_from_bones` |
| **Event** | `texturing.weight_paint.updated` |
| **Error** | `ValueError` for invalid weight or missing group; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Mesh` with `Spine` group | Caller invokes `set_weight("Mesh", group="Spine", weight=0.75)` | Selected vertices assigned weight `0.75` |
| Mesh `Mesh` | Caller passes `weight=1.5` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Weight paint latency | <= 200ms |
| Weight bounds rejection rate | 100% |

### FR-Texturing-005: Procedural Texture

**Description:** Create and configure procedural textures and texture node trees (`Texture`, `TextureNodeTree`, `TextureNodeTexNoise`, `Voronoi`, `Clouds`, `Marble`, `Wood`, `BrushTextureSlot`).

#### Business Logic
- Validate texture type against allowlist (`IMAGE`, `NOISE`, `CLOUDS`, `MARBLE`, `STUCCI`, `VORONOI`, `WOOD`, `MUSGRAVE`, `MAGIC`, `BLEND`, `DISTORTED_NOISE`).
- Support creating `bpy.data.textures` and configuring `TextureNodeTree` nodes with bounded node/link counts (`<= 256`).

#### Edge Cases
- Unsupported texture type: reject with `ValueError`.
- Node count exceeds `256`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ProceduralTextureRequestVO` (texture name, texture type, node specs, parameters) |
| **Output** | `TexturingMutationVO` with texture reference |
| **Protocol** | `ITexturingProceduralProtocol` |
| **Method** | `create_texture`, `configure_texture_nodes` |
| **Event** | `texturing.procedural.updated` |
| **Error** | `ValueError` for unsupported texture type or oversized node graph; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty texture list | Caller invokes `create_texture("BarkNoise", type="NOISE")` | `BarkNoise` procedural texture created |
| Any session | Caller passes `type="UNKNOWN"` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Procedural texture latency | <= 200ms |
| Allowlist enforcement rate | 100% |

### FR-Texturing-006: UDIM & Render Slots

**Description:** Manage UDIM tile grids and image editor render slots (`IMAGE_UL_udim_tiles`, `IMAGE_UL_render_slots`, `bpy.ops.image.tile_add`, `add_render_slot`, `clear_render_slot`, `cycle_render_slot`).

#### Business Logic
- Validate target `Image` data-block exists and UDIM tile index (`1001..2000`) is within valid UDIM range.
- Support adding, filling, and removing UDIM tiles with bounded resolution (`1..16384` px) and managing render slots (`0..32`).

#### Edge Cases
- UDIM tile number outside `1001..2000`: reject with `ValueError`.
- Target image does not exist: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `UdimTileRequestVO` (image name, tile number, width, height, slot index, operation) |
| **Output** | `TexturingMutationVO` with tile/slot state |
| **Protocol** | `ITexturingUdimProtocol` |
| **Method** | `add_udim_tile`, `remove_udim_tile`, `manage_render_slot` |
| **Event** | `texturing.udim.updated` |
| **Error** | `ValueError` for invalid UDIM number or missing image; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| UDIM image `Skin` | Caller invokes `add_udim_tile("Skin", tile_number=1002)` | Tile `1002` added to `Skin` |
| UDIM image `Skin` | Caller passes `tile_number=999` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| UDIM/slot mutation latency | <= 200ms |
| Tile range validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `TexturingOrchestrator` |
| Aggregate | `ITexturingAggregate` |
| Method | `create_image`, `open_image`, `resize_image`, `reload_image`, `transform_image`, `add_paint_slot`, `apply_texture_paint`, `project_image_paint`, `set_vertex_color`, `smooth_vertex_color`, `bake_vertex_dirt`, `adjust_vertex_color`, `set_weight`, `apply_weight_gradient`, `assign_weights_from_bones`, `create_texture`, `configure_texture_nodes`, `add_udim_tile`, `remove_udim_tile`, `manage_render_slot`, `execute` |
| Request | `ImageManagementRequestVO`, `TexturePaintRequestVO`, `VertexPaintRequestVO`, `WeightPaintRequestVO`, `ProceduralTextureRequestVO`, `UdimTileRequestVO` |
| Response | `ImageStateVO`, `TexturingMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
