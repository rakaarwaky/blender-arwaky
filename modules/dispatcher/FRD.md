# FRD — Action Dispatcher Feature

## Feature Overview
The Dispatcher is the single routing and catalog authority between consumers (CLI/MCP) and domain capabilities. It resolves actions from the catalog, validates parameters, routes execution to owning features, coordinates background submission, and returns every outcome in a unified result envelope.

## Functional Requirements

### FR-Dispatcher-001: Register and Discover Action Catalog

#### Business Logic
Register and Discover Action Catalog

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

### FR-Dispatcher-002: Validate and Dispatch Synchronous Action

#### Business Logic
Validate and Dispatch Synchronous Action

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

### FR-Dispatcher-003: Submit Background Action and Normalize Results

#### Business Logic
Submit Background Action and Normalize Results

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
- Depends On: `gateway`, `object`, `scene`, `render`, `asset`, `job`, `security`, `diagnostics`
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [BACKLOG.md](BACKLOG.md)
- [ROADMAP.md](../../ROADMAP.md)
