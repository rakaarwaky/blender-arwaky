# BACKLOG — geometry

## Progress Overview

Progress tracking for the geometry module. Entries mirror the fifteen domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Geometry-001: Graph

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Tree inspection (`inspect_group`), creation (`create_group`), socket linking (`set_link`), and modifier binding (`bind_modifier`) exist in `GeometryNodesExecutor`; baking and node-group instantiation pending `IGeometryGraphProtocol` |
| Risk | `GeometryNodesOrchestrator` currently injects single `IWaveFeatureProtocol` until subsystem protocols are split |
| Updated | 2026-12-20 |

### FR-Geometry-002: Mesh

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No mesh primitive or topological operation nodes are implemented yet; requires `IGeometryMeshProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-003: Mesh Conversion

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No mesh-to-curve/points/volume/SDF conversion nodes are implemented yet; requires `IGeometryMeshConversionProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-004: Curve

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No curve primitive or spline editing nodes are implemented yet; requires `IGeometryCurveProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-005: Curve Conversion

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No curve-to-mesh/points/grease-pencil conversion nodes are implemented yet; requires `IGeometryCurveConversionProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-006: Points

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No point distribution or instancing nodes are implemented yet; requires `IGeometryPointsProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-007: Instance

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No instance transform, rotation, scale, or clustering nodes are implemented yet; requires `IGeometryInstanceProtocol` |
| Updated | 2026-12-20 |

### FR-Geometry-008: Field

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No field access or named attribute nodes are implemented yet; requires `IGeometryFieldProtocol` |
| Updated | 2026-12-20 |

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
