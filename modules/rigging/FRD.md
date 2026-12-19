# FRD — Rigging and Deformation Feature

## Feature Overview
The Rigging module provides bounded armature inspection, pose-bone control, allow-listed bone constraints, shape-key configuration, and deformation-state inspection. It delegates all Blender access through the Gateway and avoids automatic weighting or external rig formats.

## Functional Requirements

### FR-Rigging-001: Armature Inspection and Pose Control

#### Business Logic
Armature Inspection and Pose Control

#### Edge Cases
TBD

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | TBD |
| Output | TBD |
| Protocol | TBD |
| Method | TBD |
| Event | TBD |
| Error | TBD |

#### Test
TBD

#### Metric
TBD

### FR-Rigging-002: Constraints, Shape Keys, and Deformation State

#### Business Logic
Constraints, Shape Keys, and Deformation State

#### Edge Cases
TBD

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | TBD |
| Output | TBD |
| Protocol | TBD |
| Method | TBD |
| Event | TBD |
| Error | TBD |

#### Test
TBD

#### Metric
TBD

## Public Interface

The module exposes its bounded operations through the contract protocols declared in the shared module. Implementations live in the feature capability files and are wired by the root container.

## Reference

- [PRD.md](../../PRD.md)
- Depends On: `gateway`, `dispatcher`
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [BACKLOG.md](BACKLOG.md)
- [ROADMAP.md](../../ROADMAP.md)
