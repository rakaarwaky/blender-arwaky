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
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No join, separate, proximity, raycast, or spatial transform nodes are implemented yet; requires `IGeometryTransformProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-010: UV

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No UV unwrap/pack or material assignment nodes are implemented yet; requires `IGeometryUVProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-011: Volume

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No volume or SDF grid nodes are implemented yet; requires `IGeometryVolumeProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-012: Import

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No external OBJ/STL/PLY/CSV/VDB import nodes are implemented yet; requires `IGeometryImportProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-013: Scene

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No scene object, camera, collection, or viewport reference nodes are implemented yet; requires `IGeometrySceneProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-014: Grease Pencil

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No grease-pencil layer or stroke nodes are implemented yet; requires `IGeometryGreasePencilProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-015: Routing

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No switch, list, bundle, or foreach control-flow nodes are implemented yet; requires `IGeometryRoutingProtocol` |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
