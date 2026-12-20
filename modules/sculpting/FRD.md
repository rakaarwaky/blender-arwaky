# FRD — Sculpting

## Feature Overview

The Sculpting feature sits in the high-resolution digital sculpting stage of the animation pipeline, covering Sculpt Mode configuration, brush strokes and filters, Dynamic Topology (Dyntopo), Multiresolution and Remesh, sculpt masks, and face sets (`Sculpt`, `Brush`, `MultiresModifier`, `bpy.ops.sculpt.*`). It operates through `SculptingOrchestrator` without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Sculpting-001: Sculpt Mode & Symmetry

**Description:** Configure Sculpt Mode state, mirror symmetry axes, pivot position, and sculpt data optimization (`bpy.ops.sculpt.sculptmode_toggle`, `symmetrize`, `set_pivot_position`, `optimize`).

#### Business Logic
- Validate target `MESH` object exists before toggling Sculpt Mode or updating `Sculpt` symmetry flags (`use_symmetry_x`, `use_symmetry_y`, `use_symmetry_z`).
- Support `symmetrize` with validated direction enum (`POSITIVE_X`, `NEGATIVE_X`, `POSITIVE_Y`, `NEGATIVE_Y`, `POSITIVE_Z`, `NEGATIVE_Z`) and `set_pivot_position` (`ORIGIN`, `UNMASKED`, `BORDER`, `ACTIVE`, `SURFACE`).

#### Edge Cases
- Target object is not a `MESH`: raise `ValueError`.
- Invalid symmetry direction or pivot mode enum: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SculptModeRequestVO` (object name, symmetry axes, direction, pivot mode) |
| **Output** | `SculptingMutationVO` with active mode and symmetry state |
| **Protocol** | `ISculptingModeProtocol` |
| **Method** | `set_sculpt_mode`, `symmetrize_sculpt`, `set_pivot_position` |
| **Event** | `sculpting.mode.updated` |
| **Error** | `ValueError` for non-mesh object or invalid enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Head` | Caller invokes `symmetrize_sculpt("Head", direction="POSITIVE_X")` | Mesh symmetrized along `+X` and `changed=True` |
| Camera `Cam` | Caller invokes `set_sculpt_mode("Cam")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Sculpt mode mutation latency | <= 200ms |
| Non-mesh rejection rate | 100% |

### FR-Sculpting-002: Brush Stroke

**Description:** Apply bounded sculpt brush strokes and global mesh/cloth/color filters (`Brush`, `BrushCapabilitiesSculpt`, `bpy.ops.sculpt.brush_stroke`, `mesh_filter`, `cloth_filter`, `color_filter`).

#### Business Logic
- Validate brush name (`DRAW`, `CLAY`, `CLAY_STRIPS`, `CREASE`, `SMOOTH`, `FLATTEN`, `GRAB`, `INFLATE`, `PINCH`, `SNAKE_HOOK`) and bounded stroke parameters (`radius` `1..500` px, `strength` `0.0..5.0`).
- Validate bounded stroke point sequence (`<= 1000` points) with finite 3D coordinates and pressure (`0.0..1.0`).
- Support `mesh_filter` (`SMOOTH`, `SCALE`, `INFLATE`, `SPHERE`, `RANDOM`, `RELAX`, `SURFACE_SMOOTH`) and `cloth_filter` with bounded `strength` (`-10.0..10.0`).

#### Edge Cases
- Stroke point list empty or exceeds `1000` points: reject with `ValueError`.
- Unsupported brush or filter type: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SculptStrokeRequestVO` (object name, brush type, radius, strength, stroke points, filter type) |
| **Output** | `SculptingMutationVO` with `changed` flag |
| **Protocol** | `ISculptingBrushProtocol` |
| **Method** | `apply_brush_stroke`, `apply_mesh_filter`, `apply_cloth_filter` |
| **Event** | `sculpting.stroke.applied` |
| **Error** | `ValueError` for invalid brush, bounds, or empty points; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Sphere` in Sculpt Mode | Caller invokes `apply_mesh_filter("Sphere", filter_type="SMOOTH", strength=0.5)` | Smooth filter applied and `changed=True` |
| Mesh `Sphere` | Caller passes `radius=1000` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Stroke/filter latency | <= 500ms |
| Out-of-bounds parameter rejection rate | 100% |

### FR-Sculpting-003: Dynamic Topology

**Description:** Configure Dynamic Topology (Dyntopo) subdivision, detail size, and flood fill (`bpy.ops.sculpt.dynamic_topology_toggle`, `dyntopo_detail_size_edit`, `detail_flood_fill`).

#### Business Logic
- Toggle Dyntopo on validated `MESH` objects and configure `detail_refine_method` (`SUBDIVIDE`, `COLLAPSE`, `SUBDIVIDE_COLLAPSE`) and `detail_type_method` (`RELATIVE`, `CONSTANT`, `BRUSH`, `MANUAL`).
- Enforce bounded `detail_size` (`0.1..500.0`) before executing `detail_flood_fill`.

#### Edge Cases
- `detail_size` outside `0.1..500.0` or invalid refine/type enum: reject with `ValueError`.
- Target object is not a `MESH`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `DyntopoRequestVO` (object name, enabled flag, detail size, refine method, type method, flood fill flag) |
| **Output** | `SculptingMutationVO` with Dyntopo state |
| **Protocol** | `ISculptingDyntopoProtocol` |
| **Method** | `configure_dyntopo`, `flood_fill_dyntopo` |
| **Event** | `sculpting.dyntopo.updated` |
| **Error** | `ValueError` for invalid detail size or enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Head` | Caller invokes `configure_dyntopo("Head", enabled=True, detail_size=12.0)` | Dyntopo enabled at detail size `12.0` |
| Mesh `Head` | Caller passes `detail_size=0.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Dyntopo configuration latency | <= 300ms |
| Detail-size validation accuracy | 100% |

### FR-Sculpting-004: Multiresolution & Remesh

**Description:** Manage Multiresolution subdivision levels and voxel/quad remeshing (`MultiresModifier`, `bpy.ops.object.multires_subdivide`, `bpy.ops.object.voxel_remesh`, `quadriflow_remesh`).

#### Business Logic
- Add or subdivide `MultiresModifier` levels within bounded limits (`0..6` levels) and switch sculpt/render preview levels.
- Execute `voxel_remesh` with bounded `voxel_size` (`0.001..10.0`) and `preserve_volume` flag, or `quadriflow_remesh` with bounded `target_faces` (`100..500000`).

#### Edge Cases
- `voxel_size <= 0.001` or `levels > 6`: reject with `ValueError`.
- `target_faces` outside `100..500000`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SculptRemeshRequestVO` (object name, mode, multires levels, voxel size, target faces, preserve volume) |
| **Output** | `SculptingMutationVO` with resulting vertex/face counts |
| **Protocol** | `ISculptingRemeshProtocol` |
| **Method** | `configure_multires`, `subdivide_multires`, `voxel_remesh`, `quad_remesh` |
| **Event** | `sculpting.remesh.completed` |
| **Error** | `ValueError` for out-of-bounds voxel size, levels, or face target; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Base` | Caller invokes `voxel_remesh("Base", voxel_size=0.05)` | Mesh remeshed with `0.05` voxel size |
| Mesh `Base` | Caller passes `voxel_size=0.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Remesh latency | <= 2s |
| Bounds rejection rate | 100% |

### FR-Sculpting-005: Sculpt Mask

**Description:** Initialize, filter, invert, and extract geometry from sculpt masks (`bpy.ops.sculpt.mask_init`, `mask_filter`, `mask_by_color`, `mask_from_boundary`, `mask_from_cavity`, `paint_mask_extract`).

#### Business Logic
- Initialize masks (`RANDOM_PER_VERTEX`, `RANDOM_PER_FACE_SET`, `RANDOM_PER_LOOSE_PART`) or generate masks from boundary/cavity (`threshold` `0.0..1.0`).
- Apply mask filters (`SMOOTH`, `SHARPEN`, `GROW`, `SHRINK`, `CONTRAST_INCREASE`, `CONTRAST_DECREASE`) with bounded `iterations` (`1..50`).
- Extract masked geometry into a new mesh object via `paint_mask_extract` or slice via `paint_mask_slice`.

#### Edge Cases
- `iterations` outside `1..50` or unsupported filter type: reject with `ValueError`.
- Target object is not a `MESH`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SculptMaskRequestVO` (object name, operation, filter type, iterations, threshold) |
| **Output** | `SculptingMutationVO` with `changed` flag and optional extracted object name |
| **Protocol** | `ISculptingMaskProtocol` |
| **Method** | `init_mask`, `filter_mask`, `mask_from_cavity`, `extract_masked_mesh` |
| **Event** | `sculpting.mask.updated` |
| **Error** | `ValueError` for invalid iterations or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Torso` | Caller invokes `filter_mask("Torso", filter_type="GROW", iterations=3)` | Mask grown by 3 iterations |
| Mesh `Torso` | Caller passes `iterations=100` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mask operation latency | <= 300ms |
| Iteration bounds enforcement | 100% |

### FR-Sculpting-006: Face Sets

**Description:** Create, initialize, edit, hide, and extract sculpt face sets (`bpy.ops.sculpt.face_sets_create`, `face_sets_init`, `face_set_edit`, `face_set_extract`, `face_set_change_visibility`).

#### Business Logic
- Initialize face sets from mesh attributes (`LOOSE_PARTS`, `MATERIALS`, `NORMALS`, `UV_SEAMS`, `CREASE`, `BEVEL_WEIGHT`, `FACE_SET_BOUNDARIES`).
- Edit face sets (`GROW`, `SHRINK`, `DELETE_GEOMETRY`, `FAIR_POSITIONS`, `FAIR_TANGENCY`) with bounded `strength` (`0.0..1.0`) or extract a face set into a separate mesh object.

#### Edge Cases
- Unsupported `init_mode` or `edit_mode` enum: reject with `ValueError`.
- Target object is not a `MESH`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `FaceSetRequestVO` (object name, operation, init mode, edit mode, strength) |
| **Output** | `SculptingMutationVO` with `changed` flag and optional extracted object name |
| **Protocol** | `ISculptingFaceSetProtocol` |
| **Method** | `init_face_sets`, `create_face_set`, `edit_face_set`, `extract_face_set` |
| **Event** | `sculpting.face_set.updated` |
| **Error** | `ValueError` for invalid enum or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Armor` with materials | Caller invokes `init_face_sets("Armor", mode="MATERIALS")` | Face sets initialized from material slots |
| Mesh `Armor` | Caller passes `mode="INVALID"` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Face set operation latency | <= 300ms |
| Enum validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `SculptingOrchestrator` |
| Aggregate | `ISculptingAggregate` |
| Method | `set_sculpt_mode`, `symmetrize_sculpt`, `set_pivot_position`, `apply_brush_stroke`, `apply_mesh_filter`, `apply_cloth_filter`, `configure_dyntopo`, `flood_fill_dyntopo`, `configure_multires`, `subdivide_multires`, `voxel_remesh`, `quad_remesh`, `init_mask`, `filter_mask`, `mask_from_cavity`, `extract_masked_mesh`, `init_face_sets`, `create_face_set`, `edit_face_set`, `extract_face_set`, `execute` |
| Request | `SculptModeRequestVO`, `SculptStrokeRequestVO`, `DyntopoRequestVO`, `SculptRemeshRequestVO`, `SculptMaskRequestVO`, `FaceSetRequestVO` |
| Response | `SculptingMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
