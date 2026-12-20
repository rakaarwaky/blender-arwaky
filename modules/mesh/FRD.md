# FRD — Mesh

## Feature Overview

The Mesh feature sits in the Blender geometry editing domain, invoked by the Dispatcher and MCP/CLI surfaces through `MeshOrchestrator` and delegating Blender execution to the Gateway. It provides bounded, edit-mode-independent mesh inspection, primitive generation, topological editing, cleanup, normal calculation, spatial transforms, UV/color layer management, and vertex-group/attribute operations across eight capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Mesh-001: Inspection

**Description:** Inspect mesh statistics and validate topological health without entering UI edit mode (`Mesh`, `MeshVertices`, `MeshEdges`, `MeshPolygons`, `MeshLoopTriangles`, `MeshStatVis`).

#### Business Logic
- Query bounded mesh statistics (`vertex_count`, `edge_count`, `polygon_count`, `uv_layer_count`, `has_custom_normals`) for validated `MESH` objects.
- Scan mesh topology for `loose_vertices`, `degenerate_polygons` (fewer than 3 vertices or area `<= 1e-12`), and `non_manifold_edges`, capping returned element index examples to `limit` (`1..1000`).
- Return deterministic `MeshValidationVO(valid=True)` when no findings exist.

#### Edge Cases
- Target object does not exist or `obj.type != "MESH"`: raise `ValueError` naming the object.
- `limit` is outside `1..1000`: reject with `ValueError`.
- Mesh has zero vertices or zero polygons: return `valid=True` with zero counts.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshInspectionRequestVO` (object name, validation `limit` in `1..1000`) |
| **Output** | `MeshStatisticsVO` or `MeshValidationVO` with bounded findings and example indices |
| **Protocol** | `IMeshInspectionProtocol` |
| **Method** | `get_statistics`, `validate` |
| **Event** | `mesh.inspection.completed` |
| **Error** | `ValueError` for missing/non-mesh object or invalid limit; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object with 2 loose vertices | Caller invokes `validate(object_name, limit=50)` | Returns `MeshValidationVO(valid=False)` containing `loose_vertices` count `2` |
| Non-mesh camera object | Caller invokes `get_statistics(object_name)` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mesh statistics and validation latency | <= 200ms |
| Non-mesh object rejection rate | 100% |

### FR-Mesh-002: Primitives

**Description:** Generate procedural mesh primitives inside an existing or newly created mesh data block via `bmesh.ops` (`create_cube`, `create_uvsphere`, `create_icosphere`, `create_cone`, `create_circle`, `create_grid`, `create_monkey`, `create_quadsphere`, `create_vert`).

#### Business Logic
- Validate primitive type against the bounded primitive allowlist and enforce positive finite dimensions (`size`, `radius`, `segments`, `subdivisions`).
- Cap subdivision/segment counts (`segments` `3..256`, `subdivisions` `1..6`) so primitive generation cannot exhaust memory.
- Write generated `bmesh` geometry to the target `Mesh` data block and free temporary `bmesh` buffers cleanly.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- `segments < 3`, `size <= 0`, or `subdivisions > 6`: reject with `ValueError`.
- Non-finite dimension or radius supplied: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshPrimitiveRequestVO` (object name, primitive type, size/radius, segment/subdivision counts, replace flag) |
| **Output** | `MeshMutationVO` reflecting generated primitive state |
| **Protocol** | `IMeshPrimitivesProtocol` |
| **Method** | `create_primitive` |
| **Event** | `mesh.primitive.created` |
| **Error** | `ValueError` for unsupported primitive, out-of-range segments/subdivisions, or non-positive dimensions; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty mesh object | Caller invokes `create_primitive` with `type="icosphere"`, `subdivisions=2` | Mesh data is populated with icosphere geometry and `changed=True` |
| Mesh object | Caller requests `create_uvsphere` with `segments=2` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Primitive generation latency | <= 200ms |
| Out-of-bounds segment/subdivision rejection rate | 100% |

### FR-Mesh-003: Topology

**Description:** Perform edit-mode-independent topological modeling operations via `bmesh.ops` (`extrude_face_region`, `extrude_edge_only`, `inset_region`, `inset_individual`, `bevel`, `subdivide_edges`, `unsubdivide`, `bridge_loops`, `spin`, `solidify`, `wireframe`, `mirror`, `symmetrize`, `bisect_plane`, `grid_fill`, `holes_fill`, `poke`).

#### Business Logic
- Validate topology operation name against the bounded topology allowlist and validate operation parameters (`offset`, `thickness`, `cuts`, `steps`, `angle`).
- Apply `bmesh.ops` mutations to selected element indices or the full mesh, flush back via `bm.to_mesh(mesh)`, and free the `bmesh` instance.
- Enforce bounded subdivision/spin counts (`cuts`/`steps` `1..64`) to prevent exponential geometry explosion.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- `cuts` or `steps` outside `1..64`, or negative bevel/solidify thickness where disallowed: reject with `ValueError`.
- Operation produces no topological change (such as `holes_fill` on a closed manifold mesh): return `MeshMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshTopologyRequestVO` (object name, topology operation, target element indices, offset/thickness/cuts/steps parameters) |
| **Output** | `MeshMutationVO` reflecting whether topology changed |
| **Protocol** | `IMeshTopologyProtocol` |
| **Method** | `apply_topology_operation` |
| **Event** | `mesh.topology.mutated` |
| **Error** | `ValueError` for unsupported operation, invalid bounds, or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Manifold cube mesh | Caller invokes `apply_topology_operation` with `operation="bevel"`, `offset=0.1` | Edges are beveled and `MeshMutationVO(changed=True)` is returned |
| Mesh object | Caller invokes `subdivide_edges` with `cuts=200` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Topology mutation latency | <= 250ms |
| Out-of-bounds subdivision rejection rate | 100% |

### FR-Mesh-004: Cleanup

**Description:** Sanitize and optimize mesh topology without UI edit mode (`bmesh.ops.remove_doubles`, `dissolve_degenerate`, `dissolve_verts`, `dissolve_edges`, `dissolve_faces`, `dissolve_limit`, `collapse`, `weld_verts`, `triangulate`, `join_triangles`, `beautify_fill`, `planar_faces`).

#### Business Logic
- Validate cleanup operation name against the cleanup allowlist (`remove_doubles`, `triangulate`, `dissolve_degenerate`, `dissolve_limit`, `join_triangles`, `beautify_fill`, `planar_faces`).
- Enforce finite, non-negative merge distance (`dist` in `[0.0, 10.0]`) and angle limits (`[0.0, pi]`).
- Return `changed=False` when the cleanup pass finds no elements to merge, dissolve, or triangulate.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Negative merge distance or non-finite angle limit: reject with `ValueError`.
- Mesh is already clean (no doubles or n-gons): return `MeshMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshCleanupRequestVO` (object name, cleanup operation, merge distance, angle limit) |
| **Output** | `MeshMutationVO` indicating whether elements were modified |
| **Protocol** | `IMeshCleanupProtocol` |
| **Method** | `clean_mesh` |
| **Event** | `mesh.cleanup.completed` |
| **Error** | `ValueError` for unsupported cleanup operation, invalid distance/angle, or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh with duplicate vertices | Caller invokes `clean_mesh` with `operation="remove_doubles"`, `dist=1e-5` | Duplicate vertices are merged and `changed=True` |
| Already-triangulated mesh | Caller invokes `clean_mesh` with `operation="triangulate"` | Returns `MeshMutationVO(changed=False)` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Cleanup operation latency | <= 200ms |
| Idempotent no-op detection accuracy | 100% |

### FR-Mesh-005: Normals

**Description:** Recalculate, flip, average, and smooth mesh normals and vertex surfaces (`bmesh.ops.recalc_face_normals`, `reverse_faces`, `smooth_vert`, `smooth_laplacian_vert`, `bpy.ops.mesh.average_normals`, `MeshNormalValue`).

#### Business Logic
- Validate normal operation (`recalculate_normals`, `flip_normals`, `average_normals`, `smooth_vert`, `smooth_laplacian_vert`) against the normals allowlist.
- Enforce bounded smoothing factor (`0.0..1.0`), iteration count (`1..50`), and averaging mode (`CUSTOM_NORMAL`, `FACE_AREA`, `CORNER_ANGLE`).
- Update `mesh.update()` after recalculating or flipping normals so downstream render/export sees consistent winding.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Smoothing factor outside `[0.0, 1.0]` or unsupported averaging mode: reject with `ValueError`.
- Mesh has zero faces when recalculating normals: return `MeshMutationVO(changed=False)` without error.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshNormalsRequestVO` (object name, normal operation, smoothing factor, iterations, averaging mode) |
| **Output** | `MeshMutationVO` reflecting updated normal state |
| **Protocol** | `IMeshNormalsProtocol` |
| **Method** | `update_normals` |
| **Event** | `mesh.normals.updated` |
| **Error** | `ValueError` for unsupported normal operation, invalid factor/mode, or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh with inverted face normals | Caller invokes `update_normals` with `operation="recalculate_normals"` | Face normals are recalculated outward and `changed=True` |
| Mesh object | Caller invokes `average_normals` with unknown `average_type` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Normal recalculation latency | <= 200ms |
| Out-of-bounds smoothing factor rejection rate | 100% |

### FR-Mesh-006: Transform

**Description:** Apply bounded spatial transforms, hull generation, and surface relaxation directly to mesh vertices (`bmesh.ops.translate`, `rotate`, `scale`, `transform`, `convex_hull`, `flatten`, `circularize`, `relax_edge_loops`, `space_edge_loops_evenly`).

#### Business Logic
- Validate transform operation against the mesh transform allowlist and verify all vector/matrix/angle values are finite.
- Support baking vertex-level `translate`/`rotate`/`scale` into `Mesh` data without altering object-level transforms.
- Support `convex_hull`, `flatten`, and `circularize` with bounded factor/axis parameters.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Non-finite (`NaN`/`inf`) vector or zero scale axis supplied: reject with `ValueError`.
- Mesh has zero vertices: return `MeshMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshTransformRequestVO` (object name, transform operation, vector/rotation/scale values, factor, target vertex indices) |
| **Output** | `MeshMutationVO` reflecting vertex transform state |
| **Protocol** | `IMeshTransformProtocol` |
| **Method** | `transform_geometry` |
| **Event** | `mesh.transform.applied` |
| **Error** | `ValueError` for non-finite transform values, zero scale, or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Cube mesh object | Caller invokes `transform_geometry` with `operation="scale"`, `vec=(2.0, 2.0, 2.0)` | Vertex coordinates double in mesh space and `changed=True` |
| Mesh object | Caller passes `NaN` translation vector | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mesh vertex transform latency | <= 200ms |
| Non-finite transform rejection rate | 100% |

### FR-Mesh-007: UV & Color

**Description:** Create, inspect, and pack UV layers and vertex/loop color attributes (`MeshUVLoopLayer`, `MeshLoopColorLayer`, `bpy.ops.uv.*`, `bmesh.ops.reverse_uvs`, `rotate_uvs`, `reverse_colors`, `rotate_colors`).

#### Business Logic
- Validate UV layer or color attribute names (`1..64` non-empty characters) and create missing `mesh.uv_layers` or `mesh.color_attributes` idempotently.
- Support bounded UV island operations (`unwrap`, `pack_islands`, `average_islands_scale`, `align_rotation`) with validated margin (`0.0..1.0`) and method enums.
- Support `bmesh.ops` UV/color winding adjustments (`reverse_uvs`, `rotate_uvs`, `reverse_colors`, `rotate_colors`).

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Layer name exceeds `64` characters or UV margin is outside `[0.0, 1.0]`: reject with `ValueError`.
- Requested UV layer already exists when calling `ensure_uv_layer`: return `MeshMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshUVRequestVO` (object name, UV/color layer name, operation, pack margin, alignment mode) |
| **Output** | `MeshMutationVO` with resolved layer name and change status |
| **Protocol** | `IMeshUVProtocol` |
| **Method** | `ensure_uv_layer`, `unwrap_uvs`, `pack_uv_islands`, `manage_color_layer` |
| **Event** | `mesh.uv.updated` |
| **Error** | `ValueError` for invalid layer name, out-of-range margin, or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh with no UV layers | Caller invokes `ensure_uv_layer(object_name, "UVMap")` | `UVMap` is created and `changed=True`; repeating returns `changed=False` |
| Mesh object | Caller invokes `pack_uv_islands` with `margin=-0.2` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| UV/color layer mutation latency | <= 200ms |
| Idempotent layer creation accuracy | 100% |

### FR-Mesh-008: Vertex Group & Attribute

**Description:** Create, inspect, and assign vertex groups and generic mesh attributes (`VertexGroups`, `VertexGroup`, `VertexGroupElement`, `bpy.ops.mesh.attribute_set`, `bmesh.ops.face_attribute_fill`).

#### Business Logic
- Validate vertex group or attribute names (`1..64` chars), weight values (`0.0..1.0`), and attribute domain/data types (`FLOAT`, `INT`, `FLOAT_VECTOR`, `FLOAT_COLOR`, `BOOLEAN`).
- Support creating/removing vertex groups and assigning bounded vertex weights (`REPLACE`, `ADD`, `SUBTRACT`) on validated vertex indices.
- Support creating and populating `mesh.attributes` entries on `POINT`, `EDGE`, `FACE`, or `CORNER` domains.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Vertex weight is outside `[0.0, 1.0]` or vertex index exceeds `len(mesh.vertices) - 1`: reject with `ValueError`.
- Unsupported attribute data type or domain: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MeshAttributeRequestVO` (object name, group/attribute name, domain, data type, vertex indices, weights/values) |
| **Output** | `MeshMutationVO` reflecting created or updated vertex group/attribute state |
| **Protocol** | `IMeshAttributeProtocol` |
| **Method** | `ensure_vertex_group`, `assign_vertex_weights`, `set_mesh_attribute` |
| **Event** | `mesh.attribute.updated` |
| **Error** | `ValueError` for out-of-range weight/index, unsupported domain/type, or non-mesh object; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Cube mesh object | Caller invokes `assign_vertex_weights` for group `pin` on vertices `[0, 1]` with weight `1.0` | Vertex group `pin` is created/updated with weight `1.0` and `changed=True` |
| Mesh object | Caller passes weight `1.5` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Vertex group/attribute mutation latency | <= 200ms |
| Weight/index bounds validation accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `MeshOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `get_statistics`, `validate`, `edit`, `ensure_uv_layer`, `execute` |
| Request | `MeshInspectionRequestVO`, `MeshPrimitiveRequestVO`, `MeshTopologyRequestVO`, `MeshCleanupRequestVO`, `MeshNormalsRequestVO`, `MeshTransformRequestVO`, `MeshUVRequestVO`, `MeshAttributeRequestVO` |
| Response | `MeshStatisticsVO`, `MeshValidationVO`, `MeshMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
