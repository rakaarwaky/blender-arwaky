# BACKLOG — geometry

## Progress Overview

Progress tracking for the geometry module. Entries mirror the fifteen domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Geometry-001: Graph

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | Tree inspection (`inspect_group`), creation (`create_group`), socket linking (`set_link`), modifier binding (`bind_modifier`), modifier baking (`bake_modifier`), and node-group instantiation (`instantiate_node_group`) wired via `IGeometryGraphProtocol` and `GeometryGraphExecutor` |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A graph contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-002: Mesh

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryMeshProtocol` and `GeometryMeshExecutor` wired for mesh primitives and topology configuration |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A mesh contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-003: Mesh Conversion

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryMeshConversionProtocol` and `GeometryMeshConversionExecutor` wired for mesh-to-curve/points/volume/SDF conversions |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A mesh conversion contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-004: Curve

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryCurveProtocol` and `GeometryCurveExecutor` wired for curve primitives and spline editing |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A curve contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-005: Curve Conversion

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryCurveConversionProtocol` and `GeometryCurveConversionExecutor` wired for curve-to-mesh/points/grease-pencil conversions |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A curve conversion contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-006: Points

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryPointsProtocol` and `GeometryPointsExecutor` wired for point creation, configuration, and distribution |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A points contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-007: Instance

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryInstanceProtocol` and `GeometryInstanceExecutor` wired for instance transform, rotation, scale, and clustering |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A instance contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-008: Field

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | `IGeometryFieldProtocol` and `GeometryFieldExecutor` wired for field nodes and attribute metadata queries |
| In Progress | Live Blender MCP end-to-end verification |
| Risk | None — Part A field contract is wired |
| Updated | 2026-12-21 |

### FR-Geometry-009: Transform

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometryTransformProtocol` and `GeometryTransformExecutor` wired for join, separate, set-position, and apply-transform operations |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

### FR-Geometry-010: UV

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometryUVProtocol` and `GeometryUVExecutor` wired for UV node creation, configuration, and material assignment |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

### FR-Geometry-011: Volume

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometryVolumeProtocol` and `GeometryVolumeExecutor` wired for volume node creation, configuration, and grid solving |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

### FR-Geometry-012: Import

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometryImportProtocol` and `GeometryImportExecutor` wired for external OBJ/STL/PLY/CSV/VDB import nodes |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

### FR-Geometry-013: Scene

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometrySceneProtocol` and `GeometrySceneExecutor` wired for scene object, camera, collection, and viewport reference nodes |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

### FR-Geometry-014: Grease Pencil

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometryGreasePencilProtocol` and `GeometryGreasePencilExecutor` wired for grease-pencil curve conversion and layer operations |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

### FR-Geometry-015: Routing

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IGeometryRoutingProtocol` and `GeometryRoutingExecutor` wired for switch, list, bundle, and foreach control-flow nodes |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-23 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
