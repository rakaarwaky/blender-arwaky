# FRD — Blender MCP Feature

## Feature Overview
The MCP feature is the public tool boundary of BlenderArwaky. It exposes deterministic tool schemas, routes tool calls to the owning feature aggregates, and formats aggregate outcomes into MCP-compliant responses with tracking IDs, bounded payloads, and masked secrets.

## Functional Requirements

### FR-MCP-001: Expose MCP Tools

#### Business Logic
Assemble tool schemas from the canonical dispatcher catalog and publish them with names, descriptions, parameters, examples, and availability so clients can discover the public surface.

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

### FR-MCP-002: Route Tool Calls

#### Business Logic
Route every tool call to the same feature aggregate that serves the equivalent CLI command, validating surface-level input shape before dispatch.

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

### FR-MCP-003: Format MCP Responses

#### Business Logic
Format aggregate outcomes into a unified MCP envelope with a tracking ID, oversized-response protection, and recursive secret masking before transmission.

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

The module exposes its bounded operations through the contract protocols declared in the shared MCP module. Implementations live in the feature capability files and are wired by the root container.

## Reference

- [PRD.md](../../PRD.md)
- Depends On: `asset`, `cli`, `config`, `job`, `launcher`, `security`
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [BACKLOG.md](BACKLOG.md)
- [ROADMAP.md](../../ROADMAP.md)
