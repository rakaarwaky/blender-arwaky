"""Geometry Nodes domain constants, allowlists, enums, and bounds."""

from __future__ import annotations

MIN_INSPECT_LIMIT = 1
MAX_INSPECT_LIMIT = 1000
DEFAULT_INSPECT_LIMIT = 256

MIN_NURBS_ORDER = 2
MAX_NURBS_ORDER = 5
MIN_CIRCLE_RESOLUTION = 3

VALID_BAKE_OPERATIONS: frozenset[str] = frozenset(
    {
        "bake_single",
        "pack_single",
        "unpack_single",
        "delete_single",
    }
)

VALID_MESH_BOOLEAN_MODES: frozenset[str] = frozenset(
    {
        "INTERSECT",
        "UNION",
        "DIFFERENCE",
    }
)

VALID_BOUNDARY_MODES: frozenset[str] = frozenset(
    {
        "all",
        "non-manifold",
        "crease",
    }
)

VALID_VOLUME_SAMPLING_MODES: frozenset[str] = frozenset(
    {
        "VOXEL_AMOUNT",
        "VOXEL_SIZE",
    }
)

VALID_SPLINE_TYPES: frozenset[str] = frozenset(
    {
        "BEZIER",
        "B_SPLINE",
        "NURBS",
    }
)

VALID_ROTATION_AXES: frozenset[str] = frozenset(
    {
        "X",
        "Y",
        "Z",
        "XYZ",
    }
)

VALID_ATTRIBUTE_DOMAINS: frozenset[str] = frozenset(
    {
        "POINT",
        "EDGE",
        "FACE",
        "INSTANCE",
        "OBJECT",
    }
)

VALID_GRAPH_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeGroup",
        "GeometryNodeCustomGroup",
        "GeometryNodeBake",
        "GeometryNodeApplySimulatedData",
        "NodeGroupInput",
        "NodeGroupOutput",
    }
)

VALID_MESH_PRIMITIVE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeMeshCube",
        "GeometryNodeMeshUVSphere",
        "GeometryNodeMeshIcoSphere",
        "GeometryNodeMeshCylinder",
        "GeometryNodeMeshCone",
        "GeometryNodeMeshCircle",
        "GeometryNodeMeshGrid",
        "GeometryNodeMeshLine",
    }
)

VALID_MESH_TOPOLOGY_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeMeshBoolean",
        "GeometryNodeMeshBevel",
        "GeometryNodeExtrudeMesh",
        "GeometryNodeSubdivideMesh",
        "GeometryNodeSubdivisionSurface",
        "GeometryNodeDualMesh",
        "GeometryNodeTriangulate",
        "GeometryNodeFlipFaces",
        "GeometryNodeSplitEdges",
        "GeometryNodeScaleElements",
        "GeometryNodeMergeByDistance",
    }
)

VALID_MESH_NODE_TYPES: frozenset[str] = VALID_MESH_PRIMITIVE_TYPES | VALID_MESH_TOPOLOGY_TYPES

VALID_MESH_CONVERSION_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeMeshToCurve",
        "GeometryNodeMeshToPoints",
        "GeometryNodeMeshToVolume",
        "GeometryNodeMeshToDensityGrid",
        "GeometryNodeMeshToSDFGrid",
        "GeometryNodeMeshFaceSetBoundaries",
    }
)

VALID_CURVE_PRIMITIVE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeCurvePrimitiveLine",
        "GeometryNodeCurvePrimitiveCircle",
        "GeometryNodeCurvePrimitiveBezierSegment",
        "GeometryNodeCurvePrimitiveQuadrilateral",
        "GeometryNodeCurveQuadraticBezier",
        "GeometryNodeCurveArc",
        "GeometryNodeCurveSpiral",
        "GeometryNodeCurveStar",
        "GeometryNodeConstructCurves",
        "GeometryNodeStringToCurves",
    }
)

VALID_CURVE_SPLINE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeResampleCurve",
        "GeometryNodeReverseCurve",
        "GeometryNodeSubdivideCurve",
        "GeometryNodeTrimCurve",
        "GeometryNodeInterpolateCurves",
        "GeometryNodeCurveLength",
        "GeometryNodeSplineLength",
        "GeometryNodeSplineParameter",
        "GeometryNodeSetCurveRadius",
        "GeometryNodeSetCurveTilt",
        "GeometryNodeSetCurveNormal",
        "GeometryNodeSetCurveHandlePositions",
        "GeometryNodeCurveSetHandles",
        "GeometryNodeCurveSplineType",
        "GeometryNodeSetSplineCyclic",
        "GeometryNodeSetSplineResolution",
        "GeometryNodeNURBSOrder",
        "GeometryNodeNURBSWeight",
        "GeometryNodeSetNURBSOrder",
        "GeometryNodeSetNURBSWeight",
        "GeometryNodeStringJoin",
        "GeometryNodeFilletCurve",
        "GeometryNodeDeformCurvesOnSurface",
    }
)

VALID_CURVE_NODE_TYPES: frozenset[str] = VALID_CURVE_PRIMITIVE_TYPES | VALID_CURVE_SPLINE_TYPES

VALID_CURVE_CONVERSION_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeCurveToMesh",
        "GeometryNodeCurveToPoints",
        "GeometryNodePointsToCurves",
        "GeometryNodeCurvesToGreasePencil",
        "GeometryNodeGreasePencilToCurves",
        "GeometryNodeFillCurve",
    }
)

VALID_POINTS_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodePoints",
        "GeometryNodePointsToVertices",
        "GeometryNodePointsSetType",
        "GeometryNodeDistributePointsOnFaces",
        "GeometryNodeDistributePointsInVolume",
        "GeometryNodeDistributePointsInGrid",
        "GeometryNodeMergePoints",
        "GeometryNodeSetPointRadius",
        "GeometryNodeInstanceOnPoints",
        "GeometryNodeInstancesToPoints",
        "GeometryNodeRealizeInstances",
        "GeometryNodeGeometryToInstance",
        "GeometryNodeSplitToInstances",
    }
)

VALID_INSTANCE_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeSetInstanceTransform",
        "GeometryNodeInstanceTransform",
        "GeometryNodeRotateInstances",
        "GeometryNodeScaleInstances",
        "GeometryNodeTranslateInstances",
        "GeometryNodeClusterByConnected",
        "GeometryNodeClusterByDistance",
    }
)

VALID_FIELD_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeInputPosition",
        "GeometryNodeInputNormal",
        "GeometryNodeInputTangent",
        "GeometryNodeInputID",
        "GeometryNodeInputIndex",
        "GeometryNodeInputRadius",
        "GeometryNodeInputNamedAttribute",
        "GeometryNodeInputSceneTime",
        "GeometryNodeCaptureAttribute",
        "GeometryNodeStoreNamedAttribute",
        "GeometryNodeRemoveAttribute",
        "GeometryNodeRenameAttribute",
        "GeometryNodeGetAttributeNames",
        "GeometryNodeTransferAttributes",
        "GeometryNodeAttributeStatistic",
        "GeometryNodeAttributeDomainSize",
        "GeometryNodeBlurAttribute",
        "GeometryNodeAccumulateField",
        "GeometryNodeFieldAtIndex",
        "GeometryNodeFieldOnDomain",
        "GeometryNodeFieldAverage",
        "GeometryNodeFieldMinAndMax",
        "GeometryNodeFieldVariance",
        "GeometryNodeInputMeshEdgeAngle",
        "GeometryNodeInputMeshEdgeNeighbors",
        "GeometryNodeInputMeshEdgeVertices",
        "GeometryNodeInputMeshFaceArea",
        "GeometryNodeInputMeshFaceIsPlanar",
        "GeometryNodeInputMeshFaceNeighbors",
        "GeometryNodeInputMeshIsland",
        "GeometryNodeInputMeshVertexNeighbors",
        "GeometryNodeInputInstanceBounds",
        "GeometryNodeInputInstanceReference",
        "GeometryNodeInputInstanceRotation",
        "GeometryNodeInputInstanceScale",
        "GeometryNodeInputShadeSmooth",
        "GeometryNodeInputEdgeSmooth",
    }
)

VALID_TRANSFORM_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeJoinGeometry",
        "GeometryNodeSeparateGeometry",
        "GeometryNodeSeparateComponents",
        "GeometryNodeDeleteGeometry",
        "GeometryNodeDuplicateElements",
        "GeometryNodeSortElements",
        "GeometryNodeSetPosition",
        "GeometryNodeTransform",
        "GeometryNodeBoundBox",
        "GeometryNodeConvexHull",
        "GeometryNodeProximity",
        "GeometryNodeRaycast",
        "GeometryNodeSampleNearest",
        "GeometryNodeSampleNearestSurface",
        "GeometryNodeSampleIndex",
        "GeometryNodeSampleCurve",
        "GeometryNodeSampleUVSurface",
        "GeometryNodeSetGeometryName",
        "GeometryNodeSetID",
    }
)

VALID_UV_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeUVUnwrap",
        "GeometryNodeUVPackIslands",
        "GeometryNodeUVTangent",
        "GeometryNodeSetMaterial",
        "GeometryNodeSetMaterialIndex",
        "GeometryNodeReplaceMaterial",
        "GeometryNodeMaterialSelection",
        "GeometryNodeGeometryMaterials",
        "GeometryNodeInputMaterial",
        "GeometryNodeInputMaterialIndex",
    }
)

VALID_VOLUME_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeVolumeCube",
        "GeometryNodeVolumeToMesh",
        "GeometryNodeGridVoxelize",
        "GeometryNodeGridToMesh",
        "GeometryNodeGridToPoints",
        "GeometryNodeGridAdvect",
        "GeometryNodeGridClip",
        "GeometryNodeGridCurl",
        "GeometryNodeGridDivergence",
        "GeometryNodeGridGradient",
        "GeometryNodeGridLaplacian",
        "GeometryNodeGridMean",
        "GeometryNodeGridMedian",
        "GeometryNodeGridPrune",
        "GeometryNodeGridDilateAndErode",
        "GeometryNodeGridDeactivateVoxels",
        "GeometryNodeGridSolvePoisson",
        "GeometryNodeGridTopologyBoolean",
        "GeometryNodeGridInfo",
        "GeometryNodeCubeGridTopology",
        "GeometryNodeFieldToGrid",
        "GeometryNodeSampleGrid",
        "GeometryNodeSampleGridIndex",
        "GeometryNodeGetGridNames",
        "GeometryNodeGetNamedGrid",
        "GeometryNodeStoreNamedGrid",
        "GeometryNodeSetGridBackground",
        "GeometryNodeSetGridTransform",
        "GeometryNodeSDFGridBoolean",
        "GeometryNodeSDFGridFillet",
        "GeometryNodeSDFGridLaplacian",
        "GeometryNodeSDFGridMean",
        "GeometryNodeSDFGridMeanCurvature",
        "GeometryNodeSDFGridMedian",
        "GeometryNodeSDFGridOffset",
        "GeometryNodePointsToVolume",
        "GeometryNodePointsToSDFGrid",
        "GeometryNodeMeshToDensityGrid",
    }
)

VALID_IMPORT_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeImportOBJ",
        "GeometryNodeImportSTL",
        "GeometryNodeImportPLY",
        "GeometryNodeImportCSV",
        "GeometryNodeImportVDB",
        "GeometryNodeImportSPZ",
        "GeometryNodeImportText",
        "GeometryNodeSampleSoundFrequencies",
    }
)

VALID_SCENE_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeObjectInfo",
        "GeometryNodeSelfObject",
        "GeometryNodeCameraInfo",
        "GeometryNodeBoneInfo",
        "GeometryNodeInputObject",
        "GeometryNodeInputCollection",
        "GeometryNodeCollectionInfo",
        "GeometryNodeCollectionChildren",
        "GeometryNodeInputActiveCamera",
        "GeometryNodeInputSceneTime",
        "GeometryNodeIsViewport",
        "GeometryNodeViewportTransform",
        "GeometryNodeInputIndex",
        "GeometryNodeInputID",
        "GeometryNodeIndexOfNearest",
    }
)

VALID_GREASE_PENCIL_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeGreasePencilToCurves",
        "GeometryNodeCurvesToGreasePencil",
        "GeometryNodeGreasePencilColor",
        "GeometryNodeGreasePencilOpacity",
        "GeometryNodeGreasePencilDrawTime",
        "GeometryNodeGreasePencilFillID",
        "GeometryNodeGreasePencilStrokeSoftness",
        "GeometryNodeGreasePencilStrokeVisibility",
        "GeometryNodeSetGreasePencilColor",
        "GeometryNodeSetGreasePencilDepth",
        "GeometryNodeSetGreasePencilSoftness",
        "GeometryNodeMergeLayers",
        "GeometryNodeInputNamedLayerSelection",
    }
)

VALID_ROUTING_NODE_TYPES: frozenset[str] = frozenset(
    {
        "GeometryNodeSwitch",
        "GeometryNodeIndexSwitch",
        "GeometryNodeMenuSwitch",
        "GeometryNodeTagFilter",
        "GeometryNodeCombineList",
        "GeometryNodeFilterList",
        "GeometryNodeSortList",
        "GeometryNodeListGetItem",
        "GeometryNodeListLength",
        "GeometryNodeClosureToList",
        "GeometryNodeFieldToList",
        "GeometryNodeGetGeometryBundle",
        "GeometryNodeSetGeometryBundle",
        "GeometryNodeGetGeometryComponent",
        "GeometryNodeForeachGeometryElementInput",
        "GeometryNodeForeachGeometryElementOutput",
    }
)
