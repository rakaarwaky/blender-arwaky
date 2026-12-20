# FRD — Modeling

## Feature Overview

The Modeling feature sits in the Blender geometry-creation stage of the animation pipeline, consolidating mesh editing and object-level modeling operations (`Mesh`, `BMesh`, `Object`, `Modifier`, `bpy.ops.mesh.*`, `bpy.ops.object.*`). It provides bounded, structured mesh inspection, primitive creation, topology editing, cleanup, normal control, mesh/object transforms, modifier application, UV layout, and vertex attributes through `ModelingOrchestrator` without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Modeling-001: Mesh Inspection

**Description:** Inspect mesh topology statistics, bounds, and integrity (`Mesh`, `BMesh`, `bpy.data.meshes`).

#### Business Logic
- Query vertex, edge, polygon, and triangle counts, bounding box extents, and manifold/non-manifold counts within bounded `limit` (`1..1000`).
- Validate mesh geometry via `mesh.validate()` and return structured `MeshInspectionVO`.

#### Edge Cases
- Target object does not exist or is not a `MESH` object: raise `ValueError`.
- `limit` outside `1..1000`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshInspectionRequestVO` (object name, `limit`) |
| **Output** | `MeshInspectionVO` with topology stats and validation status |
| **Protocol** | `IModelingInspectionProtocol` |
| **Method** | `get_statistics`, `validate_mesh` |
| **Event** | `modeling.mesh.inspected` |
| **Error** | `ValueError` for missing or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object `Cube` | Caller invokes `get_statistics("Cube")` | Returns `MeshInspectionVO` with 8 vertices and 6 polygons |
| Camera object `Cam` | Caller invokes `get_statistics("Cam")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Inspection latency | <= 200ms |
| Non-mesh rejection rate | 100% |

### FR-Modeling-002: Primitive Creation

**Description:** Create mesh and object primitives with bounded dimensions and placement (`bpy.ops.mesh.primitive_*_add`, `bpy.ops.object.empty_add`, `light_add`, `camera_add`).

#### Business Logic
- Validate primitive type against allowlist (`CUBE`, `SPHERE`, `CYLINDER`, `CONE`, `TORUS`, `PLANE`, `GRID`, `CIRCLE`, `MONKEY`, `EMPTY`, `LIGHT`, `CAMERA`).
- Enforce bounded `size`/`radius` (`0.0001..10000.0`), `segments` (`3..512`), and finite 3D `location` vector.

#### Edge Cases
- Unsupported primitive type: reject with `ValueError`.
- `segments` outside `3..512` or non-positive size: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PrimitiveCreationRequestVO` (primitive type, name, location, size, segments) |
| **Output** | `ModelingMutationVO` with created object name and `changed` flag |
| **Protocol** | `IModelingPrimitiveProtocol` |
| **Method** | `create_primitive` |
| **Event** | `modeling.primitive.created` |
| **Error** | `ValueError` for unsupported type or out-of-bounds dimensions; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty scene | Caller invokes `create_primitive(type="CUBE", size=2.0)` | Cube created and `changed=True` |
| Any scene | Caller passes `segments=1` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Primitive creation latency | <= 200ms |
| Parameter validation accuracy | 100% |

### FR-Modeling-003: Topology

**Description:** Perform bounded topology editing operations including extrude, inset, bevel, subdivide, loop cut, and bridge (`bpy.ops.mesh.extrude_*`, `inset`, `bevel`, `subdivide`, `bridge_edge_loops`).

#### Business Logic
- Validate target `MESH` object and bounded selection indices (`<= 10000` indices) before entering Edit Mode.
- Enforce bounded `cuts` (`1..64`), `bevel_offset` (`0.0..100.0`), and `segments` (`1..32`).

#### Edge Cases
- Target object is not a `MESH`: raise `ValueError`.
- `cuts > 64` or negative bevel offset: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `TopologyEditRequestVO` (object name, operation, selection indices, offset, cuts, segments) |
| **Output** | `ModelingMutationVO` with updated vertex/face counts |
| **Protocol** | `IModelingTopologyProtocol` |
| **Method** | `extrude`, `inset`, `bevel`, `subdivide`, `bridge_loops` |
| **Event** | `modeling.topology.updated` |
| **Error** | `ValueError` for invalid object or out-of-bounds parameters; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Cube` | Caller invokes `subdivide("Cube", cuts=2)` | Subdivision applied and face count increases |
| Mesh `Cube` | Caller passes `cuts=128` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Topology edit latency | <= 300ms |
| Parameter bounds rejection rate | 100% |

### FR-Modeling-004: Mesh Cleanup

**Description:** Merge duplicate vertices, dissolve degenerate geometry, fill holes, and triangulate or quadrangulate faces (`bpy.ops.mesh.remove_doubles`, `dissolve_degenerate`, `fill_holes`, `quads_convert_to_tris`, `tris_convert_to_quads`).

#### Business Logic
- Validate `merge_distance` (`0.0..10.0`) and `sides` (`0..64`) before running cleanup operators on a validated `MESH` object.
- Return counts of removed or converted elements in `ModelingCleanupVO`.

#### Edge Cases
- Negative `merge_distance`: reject with `ValueError`.
- Target object is not a `MESH`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshCleanupRequestVO` (object name, operation, `merge_distance`, `sides`) |
| **Output** | `ModelingCleanupVO` with removed vertex/face counts |
| **Protocol** | `IModelingCleanupProtocol` |
| **Method** | `merge_by_distance`, `dissolve_degenerate`, `fill_holes`, `convert_tris_quads` |
| **Event** | `modeling.mesh.cleaned` |
| **Error** | `ValueError` for invalid distance or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh with duplicate vertices | Caller invokes `merge_by_distance(merge_distance=0.001)` | Duplicate vertices merged and count returned |
| Mesh `Cube` | Caller passes `merge_distance=-1.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Cleanup latency | <= 250ms |
| Invalid distance rejection rate | 100% |

### FR-Modeling-005: Normals

**Description:** Recalculate, flip, and configure smooth/sharp shading normals (`bpy.ops.mesh.normals_make_consistent`, `flip_normals`, `shade_smooth`, `shade_flat`).

#### Business Logic
- Validate target `MESH` object and optional `inside` boolean or `auto_smooth_angle` (`0.0..180.0` degrees).
- Apply consistent normal orientation or shading mode and return `ModelingMutationVO`.

#### Edge Cases
- `auto_smooth_angle` outside `0.0..180.0`: reject with `ValueError`.
- Target object is not a `MESH`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshNormalsRequestVO` (object name, operation, `inside`, `angle_degrees`) |
| **Output** | `ModelingMutationVO` with `changed` flag |
| **Protocol** | `IModelingNormalsProtocol` |
| **Method** | `recalculate_normals`, `flip_normals`, `set_shading` |
| **Event** | `modeling.normals.updated` |
| **Error** | `ValueError` for invalid angle or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Sphere` | Caller invokes `set_shading("Sphere", smooth=True)` | Smooth shading applied and `changed=True` |
| Mesh `Sphere` | Caller passes `angle_degrees=200.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Normals operation latency | <= 200ms |
| Angle validation accuracy | 100% |

### FR-Modeling-006: Mesh Transform

**Description:** Apply edit-mode mesh vertex transforms, origin alignment, and mirror operations (`bpy.ops.transform.*`, `bpy.ops.object.origin_set`, `bpy.ops.mesh.symmetrize`).

#### Business Logic
- Validate finite 3D transform vectors (`translate`, `rotate`, `scale`) and `origin_type` enum (`GEOMETRY_ORIGIN`, `ORIGIN_GEOMETRY`, `ORIGIN_CURSOR`, `ORIGIN_CENTER_OF_MASS`).
- Apply transforms cleanly to mesh geometry or origin without leaving the object in an inconsistent mode.

#### Edge Cases
- Non-finite or zero scale vector: reject with `ValueError`.
- Unsupported `origin_type` enum: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshTransformRequestVO` (object name, operation, vector, `origin_type`, `axis`) |
| **Output** | `ModelingMutationVO` with `changed` flag |
| **Protocol** | `IModelingMeshTransformProtocol` |
| **Method** | `transform_geometry`, `set_origin`, `symmetrize_mesh` |
| **Event** | `modeling.mesh_transform.updated` |
| **Error** | `ValueError` for invalid vector or enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Cube` | Caller invokes `set_origin("Cube", "ORIGIN_GEOMETRY")` | Origin moved to geometry center and `changed=True` |
| Mesh `Cube` | Caller passes zero scale `(0, 0, 0)` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mesh transform latency | <= 200ms |
| Zero-scale rejection rate | 100% |

### FR-Modeling-007: Object Transform

**Description:** Set object-level location, rotation, scale, and apply transforms (`Object.location`, `rotation_euler`, `scale`, `bpy.ops.object.transform_apply`).

#### Business Logic
- Validate target object exists and all coordinate components are finite floats.
- Update `location`, `rotation_euler`, and `scale` or apply transforms to mesh data (`transform_apply`).

#### Edge Cases
- Target object does not exist: raise `ValueError`.
- `NaN` or `Inf` in transform vector: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ObjectTransformRequestVO` (object name, location, rotation, scale, apply flags) |
| **Output** | `ModelingMutationVO` with updated transform state |
| **Protocol** | `IModelingObjectTransformProtocol` |
| **Method** | `set_object_transform`, `apply_transform` |
| **Event** | `modeling.object_transform.updated` |
| **Error** | `ValueError` for missing object or non-finite values; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Object `Cube` | Caller invokes `set_object_transform("Cube", location=(1, 2, 3))` | Location updated to `(1, 2, 3)` |
| Missing object `Ghost` | Caller invokes `set_object_transform("Ghost", ...)` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Object transform latency | <= 150ms |
| Non-finite input rejection rate | 100% |

### FR-Modeling-008: Modifier

**Description:** Add, configure, apply, and remove non-destructive modifiers (`Modifier`, `SubsurfModifier`, `BevelModifier`, `BooleanModifier`, `ArrayModifier`, `MirrorModifier`, `SolidifyModifier`, `bpy.ops.object.modifier_*`).

#### Business Logic
- Validate `modifier_type` against allowlist (`SUBSURF`, `BEVEL`, `BOOLEAN`, `ARRAY`, `MIRROR`, `SOLIDIFY`, `DECIMATE`, `REMESH`, `WEIGHTED_NORMAL`).
- Enforce bounded parameters (e.g., `levels` `0..6`, `count` `1..1000`, `thickness` `-100.0..100.0`) before adding, applying, or removing modifiers.

#### Edge Cases
- Unsupported `modifier_type` or `levels > 6`: reject with `ValueError`.
- Applying a modifier that does not exist on the object: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ModifierRequestVO` (object name, modifier name, modifier type, parameter map, action) |
| **Output** | `ModelingMutationVO` reflecting modifier stack state |
| **Protocol** | `IModelingModifierProtocol` |
| **Method** | `add_modifier`, `configure_modifier`, `apply_modifier`, `remove_modifier` |
| **Event** | `modeling.modifier.updated` |
| **Error** | `ValueError` for invalid modifier type or bounds; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Cube` | Caller invokes `add_modifier("Cube", type="SUBSURF", levels=2)` | Subsurf modifier added with `levels=2` |
| Mesh `Cube` | Caller passes `levels=12` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Modifier mutation latency | <= 250ms |
| Out-of-bounds parameter rejection rate | 100% |

### FR-Modeling-009: UV Layout

**Description:** Unwrap, pack, and manage UV map layers (`MeshUVLoopLayer`, `bpy.ops.uv.unwrap`, `smart_project`, `pack_islands`, `cube_project`).

#### Business Logic
- Validate target `MESH` object and UV layer name (`1..128` chars).
- Support `unwrap`, `smart_project` (`angle_limit` `1.0..89.0`, `island_margin` `0.0..1.0`), and `pack_islands`.

#### Edge Cases
- `angle_limit` outside `1.0..89.0` or `island_margin` outside `0.0..1.0`: reject with `ValueError`.
- Target object is not a `MESH`: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `UvLayoutRequestVO` (object name, uv layer name, method, `angle_limit`, `island_margin`) |
| **Output** | `ModelingMutationVO` with UV layer state |
| **Protocol** | `IModelingUvLayoutProtocol` |
| **Method** | `unwrap_uv`, `pack_uv_islands`, `create_uv_layer` |
| **Event** | `modeling.uv.updated` |
| **Error** | `ValueError` for invalid bounds or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Cube` | Caller invokes `unwrap_uv("Cube", method="SMART_PROJECT", angle_limit=66.0)` | UV islands generated and `changed=True` |
| Mesh `Cube` | Caller passes `angle_limit=120.0` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| UV unwrap latency | <= 500ms |
| Parameter bounds rejection rate | 100% |

### FR-Modeling-010: Vertex Attribute

**Description:** Manage vertex groups, weights, and generic mesh attributes (`VertexGroup`, `VertexGroups`, `Attribute`, `AttributeGroup`, `bpy.ops.object.vertex_group_*`).

#### Business Logic
- Validate vertex group or attribute name (`1..128` chars), `domain` enum (`POINT`, `EDGE`, `FACE`, `CORNER`), and `data_type` enum (`FLOAT`, `INT`, `FLOAT_VECTOR`, `FLOAT_COLOR`, `BOOLEAN`).
- Support bounded vertex index assignment (`weight` `0.0..1.0`).

#### Edge Cases
- `weight` outside `0.0..1.0` or unsupported attribute `domain`/`data_type`: reject with `ValueError`.
- Vertex index out of mesh range: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `VertexAttributeRequestVO` (object name, group/attribute name, domain, data type, indices, weight) |
| **Output** | `ModelingMutationVO` with attribute state |
| **Protocol** | `IModelingVertexAttributeProtocol` |
| **Method** | `create_vertex_group`, `assign_vertex_weights`, `create_attribute` |
| **Event** | `modeling.vertex_attribute.updated` |
| **Error** | `ValueError` for invalid weight/domain or out-of-range index; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Cube` | Caller invokes `create_vertex_group("Cube", name="Pin")` | `Pin` vertex group created |
| Mesh `Cube` | Caller passes `weight=1.5` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Attribute mutation latency | <= 200ms |
| Weight validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `ModelingOrchestrator` |
| Aggregate | `IModelingAggregate` |
| Method | `get_statistics`, `validate_mesh`, `create_primitive`, `extrude`, `inset`, `bevel`, `subdivide`, `bridge_loops`, `merge_by_distance`, `dissolve_degenerate`, `fill_holes`, `convert_tris_quads`, `recalculate_normals`, `flip_normals`, `set_shading`, `transform_geometry`, `set_origin`, `symmetrize_mesh`, `set_object_transform`, `apply_transform`, `add_modifier`, `configure_modifier`, `apply_modifier`, `remove_modifier`, `unwrap_uv`, `pack_uv_islands`, `create_uv_layer`, `create_vertex_group`, `assign_vertex_weights`, `create_attribute`, `execute` |
| Request | `MeshInspectionRequestVO`, `PrimitiveCreationRequestVO`, `TopologyEditRequestVO`, `MeshCleanupRequestVO`, `MeshNormalsRequestVO`, `MeshTransformRequestVO`, `ObjectTransformRequestVO`, `ModifierRequestVO`, `UvLayoutRequestVO`, `VertexAttributeRequestVO` |
| Response | `MeshInspectionVO`, `ModelingCleanupVO`, `ModelingMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
