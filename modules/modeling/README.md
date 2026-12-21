# `modules/modeling`

Bounded mesh inspection, primitive creation, topology editing, mesh cleanup, and normal/shading control for Blender via the MCP gateway.

## Project Overview

`modules/modeling` provides validated, bounded Blender modeling operations organized by AES layers:
- **FR-Modeling-001 (`ModelingInspectionExecutor`)**: `get_statistics`, `validate_mesh` (`MeshInspectionRequestVO` -> `MeshInspectionVO`)
- **FR-Modeling-002 (`ModelingPrimitiveExecutor`)**: `create_primitive` (`PrimitiveCreationRequestVO` -> `ModelingMutationVO`)
- **FR-Modeling-003 (`ModelingTopologyExecutor`)**: `extrude`, `inset`, `bevel`, `subdivide`, `bridge_loops` (`TopologyEditRequestVO` -> `ModelingMutationVO`)
- **FR-Modeling-004 (`ModelingCleanupExecutor`)**: `merge_by_distance`, `dissolve_degenerate`, `fill_holes`, `convert_tris_quads` (`MeshCleanupRequestVO` -> `ModelingCleanupVO`)
- **FR-Modeling-005 (`ModelingNormalsExecutor`)**: `recalculate_normals`, `flip_normals`, `set_shading` (`MeshNormalsRequestVO` -> `ModelingMutationVO`)

## Prerequisites

- Python 3.10+
- An `IBlenderCodeExecutorProtocol`-compatible async gateway executor (such as `CodeExecutionAdapter` from `modules/gateway`; `parse_gateway_result` unwraps `ExecutionResult.data`/`.error`, `output`-attribute objects, JSON strings, and mappings)

## Quick Start

| Step | Action | Command |
| --- | --- | --- |
| 1 | Instantiate executor with gateway | `cap = ModelingPrimitiveExecutor(code_executor)` |
| 2 | Create a primitive | `await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="CUBE", name="HeroCube", size=2.0))` |
| 3 | Inspect mesh statistics | `await ModelingInspectionExecutor(code_executor).get_statistics(MeshInspectionRequestVO(object_name="HeroCube"))` |

## Reference

- `limit`: `1..1000` (`MeshInspectionRequestVO`)
- `primitive_type`: `CUBE`, `SPHERE`, `CYLINDER`, `CONE`, `TORUS`, `PLANE`, `GRID`, `CIRCLE`, `MONKEY`, `EMPTY`, `LIGHT`, `CAMERA`; `size`: `0.0001..10000.0`; `segments`: `3..512`; empty `name` lets Blender assign its default name
- `TopologyEditRequestVO`: `offset` `0.0..100.0`, `cuts` `1..64`, `segments` `1..32`, `selection_indices` up to `10000` non-negative ints
- `MeshCleanupRequestVO`: `merge_distance` `0.0..10.0`, `sides` `0..64` (`sides=3` converts quads to tris)
- `MeshNormalsRequestVO`: `angle_degrees` `None` or `0.0..180.0`
