# FRD — Layout

## Feature Overview

The Layout feature sits in the scene-assembly stage of the animation pipeline, consolidating scene hierarchy, collection organization, asset placement, object inspection/deletion, bulk cleanup, and Blender workspace/viewport layout (`Scene`, `Collection`, `LayerCollection`, `WorkSpace`, `Screen`, `Area`, `SpaceView3D`). It operates through `LayoutOrchestrator` without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Layout-001: Scene Inspection

**Description:** Inspect active scene hierarchy, object inventory, frame/unit settings, and individual object metadata (`Scene`, `ViewLayer`, `bpy.data.objects`).

#### Business Logic
- Query active scene name, unit scale, object counts, and bounded object summaries (`limit` `1..1000`).
- Support inspecting individual object properties (type, world matrix, parent, collections, dimensions) via `get_object_info`.

#### Edge Cases
- `limit` outside `1..1000`: reject with `ValueError`.
- Target object name does not exist: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SceneInspectionRequestVO` (optional object name, filter type, `limit`) |
| **Output** | `SceneInspectionVO` or `ObjectInfoVO` |
| **Protocol** | `ILayoutInspectionProtocol` |
| **Method** | `get_scene_info`, `get_object_info` |
| **Event** | `layout.scene.inspected` |
| **Error** | `ValueError` for invalid limit or missing object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with 3 objects | Caller invokes `get_scene_info(limit=100)` | Returns `SceneInspectionVO` listing 3 objects |
| Missing object `Ghost` | Caller invokes `get_object_info("Ghost")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Scene inspection latency | <= 200ms |
| Bounded-list accuracy | 100% |

### FR-Layout-002: Collection Hierarchy

**Description:** Create, link, unlink, nest, and toggle visibility of scene collections and object parenting (`Collection`, `LayerCollection`, `Object.parent`, `bpy.ops.collection.*`).

#### Business Logic
- Create named `Collection` entries (`1..128` chars) linked to the scene root or a validated parent collection.
- Link/unlink objects to collections and set object parent-child relationships while preventing cyclic parenting.
- Toggle collection viewport/render visibility (`hide_viewport`, `hide_render`).

#### Edge Cases
- Cyclic parent-child relationship attempted: reject with `ValueError`.
- Target collection or parent does not exist: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CollectionHierarchyRequestVO` (collection name, parent collection, object names, visibility flags) |
| **Output** | `LayoutMutationVO` with hierarchy state |
| **Protocol** | `ILayoutCollectionProtocol` |
| **Method** | `create_collection`, `link_to_collection`, `set_parent`, `set_collection_visibility` |
| **Event** | `layout.collection.updated` |
| **Error** | `ValueError` for cyclic parent or missing ref; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active scene | Caller invokes `create_collection(name="Props")` | `Props` collection created and linked to scene |
| Object `Chair` parented to `Chair` | Caller invokes `set_parent("Chair", "Chair")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Hierarchy mutation latency | <= 150ms |
| Cycle detection accuracy | 100% |

### FR-Layout-003: Asset Placement

**Description:** Place imported or library-linked assets into the scene at specified coordinates and target collections (`Object`, `Collection`, `bpy.data.objects`).

#### Business Logic
- Validate target asset reference exists in `bpy.data` and optional `collection_name` exists or is created on demand.
- Place object at finite 3D `location`, `rotation`, and `scale`, optionally instancing as a linked duplicate (`linked=True`).

#### Edge Cases
- Non-finite placement coordinates: reject with `ValueError`.
- Target asset reference not found: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `AssetPlacementRequestVO` (asset ref, instance name, collection name, location, rotation, scale, linked flag) |
| **Output** | `LayoutMutationVO` with placed object reference |
| **Protocol** | `ILayoutPlacementProtocol` |
| **Method** | `place_asset` |
| **Event** | `layout.asset.placed` |
| **Error** | `ValueError` for missing ref or non-finite transform; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Asset `Tree_01` available | Caller invokes `place_asset("Tree_01", location=(5, 0, 0))` | Placed at `(5, 0, 0)` and `changed=True` |
| Missing asset `Ghost` | Caller invokes `place_asset("Ghost")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Placement latency | <= 200ms |
| Reference validation rate | 100% |

### FR-Layout-004: Object Deletion

**Description:** Safely delete individual objects and optional orphan data-blocks from the scene (`bpy.data.objects.remove`, `bpy.ops.object.delete`).

#### Business Logic
- Validate target object exists and is not protected by active preservation rules before unlinking and removing.
- Optionally purge orphaned mesh/material data when `purge_data=True`.

#### Edge Cases
- Target object does not exist: raise `ValueError`.
- Protected camera/light when `force=False`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ObjectDeletionRequestVO` (object name, `purge_data`, `force`) |
| **Output** | `LayoutMutationVO` with deleted object name |
| **Protocol** | `ILayoutDeletionProtocol` |
| **Method** | `delete_object` |
| **Event** | `layout.object.deleted` |
| **Error** | `ValueError` for missing or protected object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with `TempCube` | Caller invokes `delete_object("TempCube")` | `TempCube` removed from scene |
| Missing object `Ghost` | Caller invokes `delete_object("Ghost")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Deletion latency | <= 150ms |
| Preservation guard accuracy | 100% |

### FR-Layout-005: Scene Cleanup

**Description:** Execute policy-driven bulk cleanup of unused objects and orphaned data-blocks (`bpy.ops.outliner.orphans_purge`, `bpy.data.orphans_purge`).

#### Business Logic
- Evaluate preservation policies (active cameras, lights, named protected collections) before selecting candidates for removal.
- Support `dry_run=True` preview returning candidate lists without mutating the scene.

#### Edge Cases
- Cleanup scope outside allowlist (`ORPHANS`, `EMPTY_COLLECTIONS`, `ALL_UNPROTECTED`): reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SceneCleanupRequestVO` (scope, protected names, `dry_run`) |
| **Output** | `SceneCleanupVO` with removed or candidate counts |
| **Protocol** | `ILayoutCleanupProtocol` |
| **Method** | `cleanup_scene` |
| **Event** | `layout.scene.cleaned` |
| **Error** | `ValueError` for invalid scope; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with 2 orphan meshes | Caller invokes `cleanup_scene(scope="ORPHANS", dry_run=False)` | 2 orphan meshes purged |
| Any scene | Caller passes `scope="INVALID"` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Cleanup latency | <= 500ms |
| Protected object preservation rate | 100% |

### FR-Layout-006: Workspace & Screen

**Description:** Switch workspaces, manage screen areas, and configure editor space types (`WorkSpace`, `Screen`, `Area`, `bpy.ops.screen.area_split`, `area_join`, `space_type_set_or_cycle`).

#### Business Logic
- Validate target `workspace_name` (`Layout`, `Modeling`, `Sculpting`, `Shading`, `Animation`, `Rendering`, `Compositing`) exists in `bpy.data.workspaces`.
- Support splitting/joining screen areas with bounded factor (`0.1..0.9`) and switching area `space_type` (`VIEW_3D`, `NODE_EDITOR`, `IMAGE_EDITOR`, `DOPESHEET_EDITOR`, `GRAPH_EDITOR`, `PROPERTIES`, `OUTLINER`).

#### Edge Cases
- Headless background session without GUI window: return structured non-GUI status or raise `RuntimeError` clearly indicating headless mode.
- Split factor outside `0.1..0.9`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `WorkspaceLayoutRequestVO` (workspace name, area index, space type, split direction/factor) |
| **Output** | `LayoutMutationVO` with active workspace and area summary |
| **Protocol** | `ILayoutWorkspaceProtocol` |
| **Method** | `set_workspace`, `set_area_space`, `split_area` |
| **Event** | `layout.workspace.updated` |
| **Error** | `ValueError` for invalid workspace/space type or factor; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active GUI session | Caller invokes `set_workspace("Shading")` | Active workspace switched to `Shading` |
| Any session | Caller passes `split_factor=1.5` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Workspace switch latency | <= 200ms |
| Bounds validation accuracy | 100% |

### FR-Layout-007: Viewport Navigation

**Description:** Configure 3D viewport camera framing, shading mode, and overlay settings (`SpaceView3D`, `RegionView3D`, `bpy.ops.view3d.*`).

#### Business Logic
- Support setting viewport shading mode (`WIREFRAME`, `SOLID`, `MATERIAL`, `RENDERED`), `view_perspective` (`PERSP`, `ORTHO`, `CAMERA`), and framing selected objects (`view_selected`, `view_all`).
- Validate finite `view_location` and `view_distance` (`0.01..100000.0`).

#### Edge Cases
- Unsupported shading mode or `view_distance <= 0`: reject with `ValueError`.
- No `VIEW_3D` area present in current screen: raise `RuntimeError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ViewportNavigationRequestVO` (shading mode, perspective, view location, view distance, frame target) |
| **Output** | `LayoutMutationVO` with updated viewport state |
| **Protocol** | `ILayoutViewportProtocol` |
| **Method** | `set_viewport_shading`, `frame_viewport`, `set_viewport_view` |
| **Event** | `layout.viewport.updated` |
| **Error** | `ValueError` for invalid shading mode or distance; `RuntimeError` on missing 3D viewport |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `VIEW_3D` area | Caller invokes `set_viewport_shading("RENDERED")` | Viewport shading switched to `RENDERED` |
| Any session | Caller passes `view_distance=-5.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Viewport update latency | <= 150ms |
| Enum validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `LayoutOrchestrator` |
| Aggregate | `ILayoutAggregate` |
| Method | `get_scene_info`, `get_object_info`, `create_collection`, `link_to_collection`, `set_parent`, `set_collection_visibility`, `place_asset`, `delete_object`, `cleanup_scene`, `set_workspace`, `set_area_space`, `split_area`, `set_viewport_shading`, `frame_viewport`, `set_viewport_view`, `execute` |
| Request | `SceneInspectionRequestVO`, `CollectionHierarchyRequestVO`, `AssetPlacementRequestVO`, `ObjectDeletionRequestVO`, `SceneCleanupRequestVO`, `WorkspaceLayoutRequestVO`, `ViewportNavigationRequestVO` |
| Response | `SceneInspectionVO`, `ObjectInfoVO`, `SceneCleanupVO`, `LayoutMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
