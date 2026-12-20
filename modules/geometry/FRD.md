# FRD — Geometry Nodes

## Feature Overview

The Geometry Nodes feature sits in the Blender procedural modeling domain, invoked by the Dispatcher and MCP/CLI surfaces through `GeometryNodesOrchestrator` and delegating Blender execution to the Gateway. It provides bounded, structured node-group, mesh, curve, point/instance, field/attribute, transform, volume/SDF, import, and routing operations without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Geometry-001: Graph

**Description:** Manage the Geometry Nodes tree lifecycle, socket linking, modifier binding, baking, and node-group tools (`GeometryNodeTree`, `NodesModifier`, `NodeTreeInterface`, `GeometryNodeBake`, `GeometryNodeApplySimulatedData`).

#### Business Logic
- Inspect the active `GeometryNodeTree` (`nodes`, `links`, and interface sockets within bounded `limit` `1..1000`) and toggle modifier enablement per object.
- Create `GeometryNodeTree` data blocks with validated input/output `NodeSocketGeometry` sockets and default `NodeGroupInput` / `NodeGroupOutput` wiring.
- Create or bind `NodesModifier` (`type='NODES'`) on validated `bpy.data.objects` entries without duplicating an identical binding.
- Support `GeometryNodeBake` and `GeometryNodeApplySimulatedData` operations (`bake_single`, `pack_single`, `unpack_single`, `delete_single`) with validated bake indices and modifier names.
- Instantiate and bind `GeometryNodeGroup` and `GeometryNodeCustomGroup` referencing validated `GeometryNodeTree` data blocks.

#### Edge Cases
- Referenced `GeometryNodeTree` or `bpy.data.objects` entry does not exist: raise `ValueError` naming the missing data block.
- Link between the exact same source socket and target socket already exists: return `GeometryNodeMutationVO(changed=False)` idempotently.
- `limit` outside `1..1000` on graph inspection: reject with `ValueError`.
- Bake operation with no simulation data or out-of-range bake index: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryGraphRequestVO` (group name, object name, link endpoints, modifier name, bake operation/index, limit) |
| **Output** | `GeometryNodeGroupVO` or `GeometryNodeMutationVO` with updated group/modifier/bake state |
| **Protocol** | `IGeometryGraphProtocol` |
| **Method** | `inspect_group`, `create_group`, `set_link`, `bind_modifier`, `bake_modifier`, `instantiate_node_group` |
| **Event** | `geometry.graph.mutated` |
| **Error** | `ValueError` for invalid limit, missing group/object/socket, or unsupported bake operation; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing `GeometryNodeTree` with two nodes | Caller invokes `set_link` between valid output and input sockets | Link is created and `GeometryNodeMutationVO(changed=True)` is returned; repeating returns `changed=False` |
| `bpy.data.objects` entry with no `NODES` modifier | Caller invokes `bind_modifier` with a valid group name | `NodesModifier` is created, bound to the group, and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Group inspection and link mutation latency | <= 200ms |
| Idempotent link deduplication accuracy | 100% |

### FR-Geometry-002: Mesh

**Description:** Create and configure mesh primitives and topological operations (`GeometryNodeMeshCube`, `GeometryNodeMeshUVSphere`, `GeometryNodeMeshIcoSphere`, `GeometryNodeMeshCylinder`, `GeometryNodeMeshCone`, `GeometryNodeMeshCircle`, `GeometryNodeMeshGrid`, `GeometryNodeMeshLine`, `GeometryNodeMeshBoolean`, `GeometryNodeMeshBevel`, `GeometryNodeExtrudeMesh`, `GeometryNodeSubdivideMesh`, `GeometryNodeSubdivisionSurface`, `GeometryNodeDualMesh`, `GeometryNodeTriangulate`, `GeometryNodeFlipFaces`, `GeometryNodeSplitEdges`, `GeometryNodeScaleElements`, `GeometryNodeMergeByDistance`).

#### Business Logic
- Validate mesh primitive node types against the mesh subsystem allowlist and clamp vertex/segment/radius dimensions to positive finite values.
- Validate topological operation parameters (`SubdivideMesh` cuts `>= 1`, `MergeByDistance` distance `>= 0`, `MeshBoolean` mode) before executing in Blender.
- Preserve existing upstream/downstream socket links when updating node parameters in place.

#### Edge Cases
- Negative or zero dimension supplied to `GeometryNodeMeshCube` / `MeshUVSphere` / `MeshCylinder`: reject with `ValueError`.
- `GeometryNodeSubdivideMesh` cuts value is `0` or non-integer: reject with `ValueError`.
- `GeometryNodeMeshBoolean` receives a mesh with no matching topology: return a `GeometryNodeMutationVO` message indicating an empty result.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryMeshRequestVO` (mesh node type, node name, primitive dimensions, topology operation parameters) |
| **Output** | `GeometryNodeMutationVO` reflecting created or updated mesh node state |
| **Protocol** | `IGeometryMeshProtocol` |
| **Method** | `create_mesh_primitive`, `configure_mesh_topology` |
| **Event** | `geometry.mesh.configured` |
| **Error** | `ValueError` for unsupported mesh node, non-positive dimension, or invalid subdivision count; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodeMeshCube` with dimensions `(2.0, 2.0, 2.0)` | Cube node is created with finite dimensions and `changed=True` |
| Active `GeometryNodeTree` | Caller requests `GeometryNodeMeshUVSphere` with radius `0.0` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mesh node mutation latency | <= 200ms |
| Non-positive dimension rejection rate | 100% |

### FR-Geometry-003: Mesh Conversion

**Description:** Convert mesh geometry into curves, points, volumes, or density/SDF representations (`GeometryNodeMeshToCurve`, `GeometryNodeMeshToPoints`, `GeometryNodeMeshToVolume`, `GeometryNodeMeshToDensityGrid`, `GeometryNodeMeshToSDFGrid`, `GeometryNodeMeshFaceSetBoundaries`).

#### Business Logic
- Validate conversion node types against the mesh-conversion allowlist before creation.
- Configure `GeometryNodeMeshToVolume` (`resolution`, `sampling` mode) and `GeometryNodeMeshToSDFGrid` / `MeshToDensityGrid` with positive integer resolution values.
- Validate `GeometryNodeMeshFaceSetBoundaries` boundary selection (`all` / `non-manifold` / `crease`) against supported modes.

#### Edge Cases
- `GeometryNodeMeshToVolume` resolution is `0` or non-integer: reject with `ValueError`.
- `GeometryNodeMeshToCurve` applied to a mesh without edges: allow creation and emit a warning in `GeometryNodeMutationVO`.
- Unsupported boundary mode supplied to `GeometryNodeMeshFaceSetBoundaries`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryMeshConversionRequestVO` (conversion node type, node name, resolution/sampling parameters, boundary mode) |
| **Output** | `GeometryNodeMutationVO` with resolved conversion target and optional warning |
| **Protocol** | `IGeometryMeshConversionProtocol` |
| **Method** | `create_conversion_node`, `configure_conversion_node` |
| **Event** | `geometry.mesh_conversion.configured` |
| **Error** | `ValueError` for invalid resolution, unsupported mode, or unknown conversion node; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodeMeshToPoints` with `all` vertices selected | Node is created and linked, `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeMeshToVolume` with `resolution=0` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Mesh conversion mutation latency | <= 200ms |
| Invalid resolution/mode rejection rate | 100% |

### FR-Geometry-004: Curve

**Description:** Create and configure curve primitives and spline editing nodes (`GeometryNodeCurvePrimitiveLine`, `GeometryNodeCurvePrimitiveCircle`, `GeometryNodeCurvePrimitiveBezierSegment`, `GeometryNodeCurvePrimitiveQuadrilateral`, `GeometryNodeCurveQuadraticBezier`, `GeometryNodeCurveArc`, `GeometryNodeCurveSpiral`, `GeometryNodeCurveStar`, `GeometryNodeConstructCurves`, `GeometryNodeResampleCurve`, `GeometryNodeReverseCurve`, `GeometryNodeSubdivideCurve`, `GeometryNodeTrimCurve`, `GeometryNodeInterpolateCurves`, `GeometryNodeCurveLength`, `GeometryNodeSplineLength`, `GeometryNodeSplineParameter`, `GeometryNodeSetCurveRadius`, `GeometryNodeSetCurveTilt`, `GeometryNodeSetCurveNormal`, `GeometryNodeSetCurveHandlePositions`, `GeometryNodeCurveSetHandles`, `GeometryNodeCurveSplineType`, `GeometryNodeSetSplineCyclic`, `GeometryNodeSetSplineResolution`, `GeometryNodeNURBSOrder`, `GeometryNodeNURBSWeight`, `GeometryNodeSetNURBSOrder`, `GeometryNodeSetNURBSWeight`, `GeometryNodeStringToCurves`, `GeometryNodeStringJoin`, `GeometryNodeFilletCurve`, `GeometryNodeDeformCurvesOnSurface`).

#### Business Logic
- Validate curve node types against the curve allowlist and clamp radius, resolution, and segment counts to positive finite values.
- Validate spline type enums (`BEZIER`, `B_SPLINE`, `NURBS`) and NURBS order (`2..5`) before binding to `GeometryNodeCurveSplineType` / `SetNURBSOrder`.
- Preserve cyclic/resolution state when updating `GeometryNodeSetSplineCyclic` and `SetSplineResolution` in place.

#### Edge Cases
- `GeometryNodeCurvePrimitiveCircle` resolution is `< 3`: reject with `ValueError`.
- Non-finite radius supplied to `GeometryNodeSetCurveRadius`: reject with `ValueError`.
- `GeometryNodeStringToCurves` references a missing string attribute: emit a warning in `GeometryNodeMutationVO`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryCurveRequestVO` (curve node type, node name, primitive dimensions, spline type/order/weight, resolution) |
| **Output** | `GeometryNodeMutationVO` reflecting created or updated curve node state |
| **Protocol** | `IGeometryCurveProtocol` |
| **Method** | `create_curve_primitive`, `configure_curve_spline` |
| **Event** | `geometry.curve.configured` |
| **Error** | `ValueError` for invalid resolution/radius or unsupported spline enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodeCurvePrimitiveCircle` with `resolution=32` | Circle node is created with 32 segments and `changed=True` |
| Active `GeometryNodeTree` | Caller sets `GeometryNodeSetCurveRadius` to `NaN` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Curve node mutation latency | <= 200ms |
| Invalid resolution/radius rejection rate | 100% |

### FR-Geometry-005: Curve Conversion

**Description:** Convert curve geometry to meshes, points, or grease-pencil representations (`GeometryNodeCurveToMesh`, `GeometryNodeCurveToPoints`, `GeometryNodePointsToCurves`, `GeometryNodeCurvesToGreasePencil`, `GeometryNodeGreasePencilToCurves`, `GeometryNodeFillCurve`).

#### Business Logic
- Validate conversion node types against the curve-conversion allowlist before creation.
- Configure `GeometryNodeCurveToMesh` profile curve with validated point/vertex counts.
- Support grease-pencil round-trip (`CurvesToGreasePencil`, `GreasePencilToCurves`) with validated layer references.

#### Edge Cases
- `GeometryNodeCurveToMesh` receives a profile with zero points: reject with `ValueError`.
- `GeometryNodeCurvesToGreasePencil` references a missing grease-pencil object: raise `ValueError` naming the missing object.
- `GeometryNodeFillCurve` on an open curve: allow creation and emit a warning in `GeometryNodeMutationVO`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryCurveConversionRequestVO` (conversion node type, node name, profile reference, layer reference) |
| **Output** | `GeometryNodeMutationVO` with resolved conversion target and optional warning |
| **Protocol** | `IGeometryCurveConversionProtocol` |
| **Method** | `create_curve_conversion`, `configure_curve_conversion` |
| **Event** | `geometry.curve_conversion.configured` |
| **Error** | `ValueError` for empty profile, missing grease-pencil object, or unsupported conversion node; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` with a valid curve | Caller creates `GeometryNodeCurveToMesh` with a 4-point profile | Node is created and linked with `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeCurveToMesh` with an empty profile | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Curve conversion mutation latency | <= 200ms |
| Invalid profile rejection rate | 100% |

### FR-Geometry-006: Points

**Description:** Create and configure point creation, distribution, and instance nodes (`GeometryNodePoints`, `GeometryNodePointsToVertices`, `GeometryNodePointsSetType`, `GeometryNodeDistributePointsOnFaces`, `GeometryNodeDistributePointsInVolume`, `GeometryNodeDistributePointsInGrid`, `GeometryNodeMergePoints`, `GeometryNodeSetPointRadius`, `GeometryNodeInstanceOnPoints`, `GeometryNodeInstancesToPoints`, `GeometryNodeRealizeInstances`, `GeometryNodeGeometryToInstance`, `GeometryNodeSplitToInstances`).

#### Business Logic
- Validate point/instance node types against the points subsystem allowlist and clamp density/count values to non-negative integers.
- Configure `GeometryNodeDistributePointsOnFaces` / `InVolume` / `InGrid` with bounded density (`>= 0`) and seed values.
- Support instance creation (`InstanceOnPoints`), realization (`RealizeInstances`), and splitting (`SplitToInstances`) with validated source geometry references.

#### Edge Cases
- `GeometryNodePoints` count is negative or zero: reject with `ValueError`.
- `GeometryNodeDistributePointsInGrid` grid dimensions contain a `0` or negative axis: reject with `ValueError`.
- `GeometryNodeRealizeInstances` receives no valid instances: emit a warning in `GeometryNodeMutationVO`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryPointsRequestVO` (point/instance node type, node name, count/density, seed, grid dimensions) |
| **Output** | `GeometryNodeMutationVO` reflecting created or updated point/instance node state |
| **Protocol** | `IGeometryPointsProtocol` |
| **Method** | `create_points_node`, `configure_points_node`, `distribute_points` |
| **Event** | `geometry.points.configured` |
| **Error** | `ValueError` for invalid count/density, unsupported node type, or missing source geometry; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodePoints` with `count=100` | Points node is created with 100 elements and `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeDistributePointsInGrid` with negative grid axis | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Point/instance node mutation latency | <= 200ms |
| Invalid density/dimension rejection rate | 100% |

### FR-Geometry-007: Instance

**Description:** Transform, rotate, scale, and cluster instances (`GeometryNodeSetInstanceTransform`, `GeometryNodeInstanceTransform`, `GeometryNodeRotateInstances`, `GeometryNodeScaleInstances`, `GeometryNodeTranslateInstances`, `GeometryNodeClusterByConnected`, `GeometryNodeClusterByDistance`).

#### Business Logic
- Validate instance transform/rotation/scale parameters as finite values before binding to nodes.
- Configure `GeometryNodeClusterByDistance` with a positive clustering threshold.
- Preserve rotation axis/order validation for `GeometryNodeRotateInstances` (axis enums such as `X`, `Y`, `Z`, `XYZ`).

#### Edge Cases
- Non-finite rotation angle or scale factor supplied: reject with `ValueError`.
- `GeometryNodeClusterByDistance` threshold is `0` or negative: reject with `ValueError`.
- Unsupported rotation axis string: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryInstanceRequestVO` (instance node type, node name, translation/rotation/scale values, clustering threshold/axis) |
| **Output** | `GeometryNodeMutationVO` reflecting applied instance transform configuration |
| **Protocol** | `IGeometryInstanceProtocol` |
| **Method** | `create_instance_transform`, `configure_instance_transform` |
| **Event** | `geometry.instance.configured` |
| **Error** | `ValueError` for non-finite values, invalid axis, or unsupported node type; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` with instances | Caller invokes `configure_instance_transform` with a `90°` rotation about `Z` | Instance rotation is applied and `changed=True` |
| Active `GeometryNodeTree` | Caller sets `GeometryNodeClusterByDistance` threshold to `-1` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Instance transform mutation latency | <= 200ms |
| Non-finite transform rejection rate | 100% |

### FR-Geometry-008: Field

**Description:** Read and write geometry fields, attributes, and per-domain data (`GeometryNodeInputPosition`, `GeometryNodeInputNormal`, `GeometryNodeInputTangent`, `GeometryNodeInputID`, `GeometryNodeInputIndex`, `GeometryNodeInputRadius`, `GeometryNodeInputNamedAttribute`, `GeometryNodeInputSceneTime`, `GeometryNodeCaptureAttribute`, `GeometryNodeStoreNamedAttribute`, `GeometryNodeRemoveAttribute`, `GeometryNodeRenameAttribute`, `GeometryNodeGetAttributeNames`, `GeometryNodeTransferAttributes`, `GeometryNodeAttributeStatistic`, `GeometryNodeAttributeDomainSize`, `GeometryNodeBlurAttribute`, `GeometryNodeAccumulateField`, `GeometryNodeFieldAtIndex`, `GeometryNodeFieldOnDomain`, `GeometryNodeFieldAverage`, `GeometryNodeFieldMinAndMax`, `GeometryNodeFieldVariance`, `GeometryNodeInputMeshEdgeAngle`, `GeometryNodeInputMeshEdgeNeighbors`, `GeometryNodeInputMeshEdgeVertices`, `GeometryNodeInputMeshFaceArea`, `GeometryNodeInputMeshFaceIsPlanar`, `GeometryNodeInputMeshFaceNeighbors`, `GeometryNodeInputMeshIsland`, `GeometryNodeInputMeshVertexNeighbors`, `GeometryNodeInputInstanceBounds`, `GeometryNodeInputInstanceReference`, `GeometryNodeInputInstanceRotation`, `GeometryNodeInputInstanceScale`, `GeometryNodeInputShadeSmooth`, `GeometryNodeInputEdgeSmooth`).

#### Business Logic
- Validate field/attribute node types against the field subsystem allowlist and confirm attribute domain (`POINT`, `EDGE`, `FACE`, `INSTANCE`, `OBJECT`) matches the requested source.
- Configure `GeometryNodeStoreNamedAttribute` / `RemoveAttribute` / `RenameAttribute` with validated attribute names (non-empty, no reserved characters).
- Support `GeometryNodeFieldOnDomain` interpolation between `POINT`, `EDGE`, `FACE`, `INSTANCE`, and `OBJECT` domains.

#### Edge Cases
- Referenced named attribute does not exist on the source geometry: emit a warning and return default value.
- `GeometryNodeBlurAttribute` radius is negative: reject with `ValueError`.
- Attribute name supplied to `GeometryNodeStoreNamedAttribute` is empty or contains invalid characters: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryFieldRequestVO` (field/attribute node type, node name, attribute name, domain, interpolation mode) |
| **Output** | `GeometryNodeMutationVO` or `CompositorGraphVO`-equivalent `GeometryNodeGroupVO` containing resolved attribute metadata |
| **Protocol** | `IGeometryFieldProtocol` |
| **Method** | `create_field_node`, `configure_field_node`, `query_attribute_metadata` |
| **Event** | `geometry.field.configured` |
| **Error** | `ValueError` for invalid attribute name, unsupported domain, or missing source geometry; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodeStoreNamedAttribute` with attribute `custom_weight` on `POINT` domain | Attribute is stored and `changed=True` |
| Active `GeometryNodeTree` | Caller requests `GeometryNodeInputNamedAttribute` for a missing attribute | Default value is returned and a warning is emitted |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Field/attribute mutation latency | <= 200ms |
| Invalid attribute name rejection rate | 100% |

### FR-Geometry-009: Transform

**Description:** Join, separate, delete, duplicate, and spatially transform geometry (`GeometryNodeJoinGeometry`, `GeometryNodeSeparateGeometry`, `GeometryNodeSeparateComponents`, `GeometryNodeDeleteGeometry`, `GeometryNodeDuplicateElements`, `GeometryNodeSortElements`, `GeometryNodeSetPosition`, `GeometryNodeTransform`, `GeometryNodeBoundBox`, `GeometryNodeConvexHull`, `GeometryNodeProximity`, `GeometryNodeRaycast`, `GeometryNodeSampleNearest`, `GeometryNodeSampleNearestSurface`, `GeometryNodeSampleIndex`, `GeometryNodeSampleCurve`, `GeometryNodeSampleUVSurface`, `GeometryNodeSetPosition`, `GeometryNodeSetGeometryName`, `GeometryNodeSetID`).

#### Business Logic
- Validate join/separate/delete/duplicate operations against the transform subsystem allowlist.
- Configure `GeometryNodeSetPosition` and `GeometryNodeTransform` with finite translation/rotation/scale values.
- Validate `GeometryNodeRaycast` / `SampleNearest` / `SampleNearestSurface` hit-test parameters (positive distance bounds where applicable).

#### Edge Cases
- `GeometryNodeJoinGeometry` receives no valid geometry inputs: emit a warning in `GeometryNodeMutationVO`.
- `GeometryNodeSetPosition` supplied with non-finite translation: reject with `ValueError`.
- `GeometryNodeRaycast` distance bound is negative: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryTransformRequestVO` (transform node type, node name, position/scale/rotation, selection mode, distance bounds) |
| **Output** | `GeometryNodeMutationVO` reflecting applied spatial transformation |
| **Protocol** | `IGeometryTransformProtocol` |
| **Method** | `join_geometry`, `separate_geometry`, `set_position`, `apply_transform` |
| **Event** | `geometry.transform.configured` |
| **Error** | `ValueError` for non-finite values, invalid selection mode, or unsupported node type; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` with two mesh branches | Caller invokes `join_geometry` | Both branches are joined and `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeSetPosition` with `NaN` translation | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Transform mutation latency | <= 200ms |
| Non-finite spatial value rejection rate | 100% |

### FR-Geometry-010: UV

**Description:** Manipulate UV coordinates and material assignment (`GeometryNodeUVUnwrap`, `GeometryNodeUVPackIslands`, `GeometryNodeUVTangent`, `GeometryNodeSetMaterial`, `GeometryNodeSetMaterialIndex`, `GeometryNodeReplaceMaterial`, `GeometryNodeMaterialSelection`, `GeometryNodeGeometryMaterials`, `GeometryNodeInputMaterial`, `GeometryNodeInputMaterialIndex`).

#### Business Logic
- Validate UV/material node types against the UV/material allowlist.
- Configure `GeometryNodeUVPackIslands` with positive overlap margin and scale factor.
- Support `GeometryNodeSetMaterial` / `ReplaceMaterial` by binding validated `bpy.data.materials` entries.

#### Edge Cases
- `GeometryNodeSetMaterial` references a missing `bpy.data.materials` entry: raise `ValueError` naming the material.
- `GeometryNodeUVPackIslands` margin is negative: reject with `ValueError`.
- `GeometryNodeMaterialSelection` receives no material inputs: emit a warning in `GeometryNodeMutationVO`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryUVRequestVO` (UV/material node type, node name, material name, margin/scale parameters) |
| **Output** | `GeometryNodeMutationVO` reflecting applied UV or material state |
| **Protocol** | `IGeometryUVProtocol` |
| **Method** | `create_uv_node`, `configure_uv_node`, `assign_material` |
| **Event** | `geometry.uv.configured` |
| **Error** | `ValueError` for missing material, negative margin, or unsupported node type; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller assigns `bpy.data.materials["PrincipledBSDF"]` via `assign_material` | Material is applied and `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeUVPackIslands` with negative margin | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| UV/material mutation latency | <= 200ms |
| Missing material rejection rate | 100% |

### FR-Geometry-011: Volume

**Description:** Create, convert, and solve volume and SDF grid representations (`GeometryNodeVolumeCube`, `GeometryNodeVolumeToMesh`, `GeometryNodeGridVoxelize`, `GeometryNodeGridToMesh`, `GeometryNodeGridToPoints`, `GeometryNodeGridAdvect`, `GeometryNodeGridClip`, `GeometryNodeGridCurl`, `GeometryNodeGridDivergence`, `GeometryNodeGridGradient`, `GeometryNodeGridLaplacian`, `GeometryNodeGridMean`, `GeometryNodeGridMedian`, `GeometryNodeGridPrune`, `GeometryNodeGridDilateAndErode`, `GeometryNodeGridDeactivateVoxels`, `GeometryNodeGridSolvePoisson`, `GeometryNodeGridTopologyBoolean`, `GeometryNodeGridInfo`, `GeometryNodeCubeGridTopology`, `GeometryNodeFieldToGrid`, `GeometryNodeSampleGrid`, `GeometryNodeSampleGridIndex`, `GeometryNodeGetGridNames`, `GeometryNodeGetNamedGrid`, `GeometryNodeStoreNamedGrid`, `GeometryNodeSetGridBackground`, `GeometryNodeSetGridTransform`, `GeometryNodeSDFGridBoolean`, `GeometryNodeSDFGridFillet`, `GeometryNodeSDFGridLaplacian`, `GeometryNodeSDFGridMean`, `GeometryNodeSDFGridMeanCurvature`, `GeometryNodeSDFGridMedian`, `GeometryNodeSDFGridOffset`, `GeometryNodePointsToVolume`, `GeometryNodePointsToSDFGrid`, `GeometryNodeMeshToDensityGrid`).

#### Business Logic
- Validate volume/grid node types against the volume subsystem allowlist and clamp grid resolution to positive integers.
- Configure `GeometryNodeGridSolvePoisson` / `GridCurl` / `GridAdvect` with bounded iteration counts and positive velocity scales.
- Support SDF grid boolean, fillet, and offset operations with positive fillet radius and bounded offset values.

#### Edge Cases
- `GeometryNodeVolumeCube` dimensions are non-positive: reject with `ValueError`.
- `GeometryNodeGridVoxelize` resolution axis is `0`: reject with `ValueError`.
- `GeometryNodeSDFGridOffset` value is non-finite: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryVolumeRequestVO` (volume/grid node type, node name, resolution dimensions, iteration count, fillet/offset values) |
| **Output** | `GeometryNodeMutationVO` reflecting created or updated volume/SDF node state |
| **Protocol** | `IGeometryVolumeProtocol` |
| **Method** | `create_volume_node`, `configure_volume_node`, `solve_grid` |
| **Event** | `geometry.volume.configured` |
| **Error** | `ValueError` for non-positive resolution, invalid iteration count, or unsupported node type; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodeVolumeCube` with dimensions `(1.0, 1.0, 1.0)` | Volume node is created and `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeGridVoxelize` with resolution `(64, 0, 64)` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Volume node mutation latency | <= 250ms |
| Non-positive resolution rejection rate | 100% |

### FR-Geometry-012: Import

**Description:** Import external mesh/text data into Geometry Nodes (`GeometryNodeImportOBJ`, `GeometryNodeImportSTL`, `GeometryNodeImportPLY`, `GeometryNodeImportCSV`, `GeometryNodeImportVDB`, `GeometryNodeImportSPZ`, `GeometryNodeImportText`, `GeometryNodeSampleSoundFrequencies`).

#### Business Logic
- Validate import file node types against the import allowlist and resolve file paths against validated workspace-relative paths before binding to a node.
- Configure `GeometryNodeImportCSV` column mappings and `GeometryNodeImportText` font/size parameters with validated values.
- Support audio sampling via `GeometryNodeSampleSoundFrequencies` with validated audio data-block references.

#### Edge Cases
- Referenced file path does not exist or is outside the permitted workspace: reject with `ValueError` before executing in Blender.
- `GeometryNodeImportCSV` header row has zero columns: raise `ValueError`.
- Unsupported import format extension: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryImportRequestVO` (import node type, node name, file path, column/font parameters) |
| **Output** | `GeometryNodeMutationVO` with resolved import path and column/font configuration |
| **Protocol** | `IGeometryImportProtocol` |
| **Method** | `create_import_node`, `configure_import_node` |
| **Event** | `geometry.import.configured` |
| **Error** | `ValueError` for missing/invalid file path, empty CSV header, or unsupported format; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` with a valid `.obj` file in the workspace | Caller creates `GeometryNodeImportOBJ` pointing to the file | Import node is created with a resolved path and `changed=True` |
| Active `GeometryNodeTree` | Caller creates `GeometryNodeImportSTL` pointing to a missing file | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Import node mutation latency | <= 250ms |
| Invalid file path rejection rate | 100% |

### FR-Geometry-013: Scene

**Description:** Reference scene objects, cameras, collections, and viewports (`GeometryNodeObjectInfo`, `GeometryNodeSelfObject`, `GeometryNodeCameraInfo`, `GeometryNodeBoneInfo`, `GeometryNodeInputObject`, `GeometryNodeInputCollection`, `GeometryNodeCollectionInfo`, `GeometryNodeCollectionChildren`, `GeometryNodeInputActiveCamera`, `GeometryNodeInputSceneTime`, `GeometryNodeIsViewport`, `GeometryNodeViewportTransform`, `GeometryNodeInputIndex`, `GeometryNodeInputID`, `GeometryNodeIndexOfNearest`).

#### Business Logic
- Validate scene reference node types against the scene subsystem allowlist.
- Configure `GeometryNodeObjectInfo` / `CameraInfo` / `BoneInfo` with validated `bpy.data` object, camera, or armature-bone references.
- Support viewport-only evaluation (`GeometryNodeIsViewport`, `GeometryNodeViewportTransform`) with bounded transformation parameters.

#### Edge Cases
- `GeometryNodeObjectInfo` references a missing `bpy.data.objects` entry: raise `ValueError` naming the object.
- `GeometryNodeCameraInfo` used in a scene with no active camera: emit a warning in `GeometryNodeMutationVO`.
- Unsupported collection reference supplied to `GeometryNodeInputCollection`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometrySceneRequestVO` (scene node type, node name, object/camera/collection reference name) |
| **Output** | `GeometryNodeMutationVO` with resolved scene reference and optional warning |
| **Protocol** | `IGeometrySceneProtocol` |
| **Method** | `create_scene_reference`, `configure_scene_reference` |
| **Event** | `geometry.scene.configured` |
| **Error** | `ValueError` for missing scene reference, unsupported collection, or invalid node type; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` with `bpy.data.objects["Cube"]` present | Caller creates `GeometryNodeObjectInfo` referencing `Cube` | Object reference is resolved and `changed=True` |
| Active `GeometryNodeTree` | Caller creates `GeometryNodeObjectInfo` referencing a missing object | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Scene reference mutation latency | <= 200ms |
| Missing object reference rejection rate | 100% |

### FR-Geometry-014: Grease Pencil

**Description:** Manage grease-pencil curve conversion and layer operations (`GeometryNodeGreasePencilToCurves`, `GeometryNodeCurvesToGreasePencil`, `GeometryNodeGreasePencilColor`, `GeometryNodeGreasePencilOpacity`, `GeometryNodeGreasePencilDrawTime`, `GeometryNodeGreasePencilFillID`, `GeometryNodeGreasePencilStrokeSoftness`, `GeometryNodeGreasePencilStrokeVisibility`, `GeometryNodeSetGreasePencilColor`, `GeometryNodeSetGreasePencilDepth`, `GeometryNodeSetGreasePencilSoftness`, `GeometryNodeMergeLayers`, `GeometryNodeInputNamedLayerSelection`).

#### Business Logic
- Validate grease-pencil node types against the grease-pencil allowlist.
- Configure `GeometryNodeSetGreasePencilColor` / `Softness` / `Depth` with validated color tuples (`0..1` RGB) and bounded opacity values.
- Support `GeometryNodeMergeLayers` and `GeometryNodeInputNamedLayerSelection` with validated grease-pencil layer names.

#### Edge Cases
- RGB color component outside `0..1` range supplied to `GeometryNodeSetGreasePencilColor`: reject with `ValueError`.
- `GeometryNodeInputNamedLayerSelection` references a missing layer: emit a warning in `GeometryNodeMutationVO`.
- `GeometryNodeGreasePencilOpacity` value is negative: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryGreasePencilRequestVO` (grease-pencil node type, node name, layer name, color tuple, opacity/depth/softness) |
| **Output** | `GeometryNodeMutationVO` reflecting created or updated grease-pencil node state |
| **Protocol** | `IGeometryGreasePencilProtocol` |
| **Method** | `create_grease_pencil_node`, `configure_grease_pencil_node` |
| **Event** | `geometry.grease_pencil.configured` |
| **Error** | `ValueError` for out-of-range color/opacity, missing layer, or unsupported node type; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` with grease-pencil layer data | Caller creates `GeometryNodeSetGreasePencilColor` with color `(0.0, 1.0, 0.0)` | Color is applied and `changed=True` |
| Active `GeometryNodeTree` | Caller sets `GeometryNodeSetGreasePencilColor` to `(1.0, -1.0, 0.0)` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Grease-pencil node mutation latency | <= 200ms |
| Out-of-range color rejection rate | 100% |

### FR-Geometry-015: Routing

**Description:** Manage flow control, list operations, and geometry routing nodes (`GeometryNodeSwitch`, `GeometryNodeIndexSwitch`, `GeometryNodeMenuSwitch`, `GeometryNodeTagFilter`, `GeometryNodeCombineList`, `GeometryNodeFilterList`, `GeometryNodeSortList`, `GeometryNodeListGetItem`, `GeometryNodeListLength`, `GeometryNodeClosureToList`, `GeometryNodeFieldToList`, `GeometryNodeGetGeometryBundle`, `GeometryNodeSetGeometryBundle`, `GeometryNodeGetGeometryComponent`, `GeometryNodeForeachGeometryElementInput`, `GeometryNodeForeachGeometryElementOutput`).

#### Business Logic
- Validate routing/switch node types against the routing allowlist before creation.
- Configure `GeometryNodeSwitch` / `IndexSwitch` / `MenuSwitch` with validated index or menu-item selections.
- Support list operations (`CombineList`, `FilterList`, `SortList`, `ListGetItem`, `ListLength`) with bounded index ranges.

#### Edge Cases
- `GeometryNodeListGetItem` index is outside the list bounds: reject with `ValueError`.
- `GeometryNodeTagFilter` references a missing tag: emit a warning in `GeometryNodeMutationVO`.
- Unsupported switch node type: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GeometryRoutingRequestVO` (routing node type, node name, index/menu selection, tag value, list item index) |
| **Output** | `GeometryNodeMutationVO` reflecting created or updated routing node state |
| **Protocol** | `IGeometryRoutingProtocol` |
| **Method** | `create_routing_node`, `configure_routing_node` |
| **Event** | `geometry.routing.configured` |
| **Error** | `ValueError` for out-of-bounds list index, unsupported node type, or missing tag; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Active `GeometryNodeTree` | Caller creates `GeometryNodeSwitch` with two branches and selection index `0` | Switch node is created with branch 0 active and `changed=True` |
| Active `GeometryNodeTree` | Caller configures `GeometryNodeListGetItem` with index `10` on a 3-element list | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Routing node mutation latency | <= 200ms |
| Out-of-bounds index rejection rate | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `GeometryNodesOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `inspect_group`, `create_group`, `set_link`, `bind_modifier`, `execute` |
| Request | `GeometryGraphRequestVO`, `GeometryMeshRequestVO`, `GeometryMeshConversionRequestVO`, `GeometryCurveRequestVO`, `GeometryCurveConversionRequestVO`, `GeometryPointsRequestVO`, `GeometryInstanceRequestVO`, `GeometryFieldRequestVO`, `GeometryTransformRequestVO`, `GeometryUVRequestVO`, `GeometryVolumeRequestVO`, `GeometryImportRequestVO`, `GeometrySceneRequestVO`, `GeometryGreasePencilRequestVO`, `GeometryRoutingRequestVO` |
| Response | `GeometryNodeGroupVO`, `GeometryNodeMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
