# BACKLOG — mesh

## Progress Overview

Progress tracking for the mesh module. Entries mirror the eight domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Mesh-001: Inspection

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `get_statistics` and `validate` (`loose_vertices`, `degenerate_polygons`, `non_manifold_edges` with bounded `limit`) implemented in `MeshExecutor` |
| In Progress | None |
| Risk | `MeshOrchestrator` currently injects single `IWaveFeatureProtocol` until subsystem protocols are split |
| Updated | 2026-12-20 |

### FR-Mesh-002: Primitives

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `bmesh.ops.create_*` primitive generation operations are implemented yet; requires `IMeshPrimitivesProtocol` |
| Updated | 2026-12-20 |

### FR-Mesh-003: Topology

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No extrude, inset, bevel, subdivide, bridge, solidify, or mirror topology operations are implemented yet; requires `IMeshTopologyProtocol` |
| Updated | 2026-12-20 |

### FR-Mesh-004: Cleanup

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `triangulate` and `remove_doubles` exist in `MeshExecutor.edit()`; `dissolve_*`, `join_triangles`, `beautify_fill`, and `planar_faces` pending `IMeshCleanupProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Mesh-005: Normals

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `recalculate_normals` exists in `MeshExecutor.edit()`; `reverse_faces`, `average_normals`, `smooth_vert`, and `smooth_laplacian_vert` pending `IMeshNormalsProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Mesh-006: Transform

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No vertex-level `translate`, `rotate`, `scale`, `convex_hull`, `flatten`, or `circularize` operations are implemented yet; requires `IMeshTransformProtocol` |
| Updated | 2026-12-20 |

### FR-Mesh-007: UV & Color

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | `ensure_uv_layer` exists in `MeshExecutor`; `unwrap_uvs`, `pack_uv_islands`, and `color_attributes` operations pending `IMeshUVProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Mesh-008: Vertex Group & Attribute

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `VertexGroups` or `mesh.attributes` operations are implemented yet; requires `IMeshAttributeProtocol` |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
