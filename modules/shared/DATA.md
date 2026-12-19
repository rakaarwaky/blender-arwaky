# DATA — shared

## Data Overview

The shared layer manages the domain types every feature consumes: taxonomy value objects, error categories and events, and the contract protocols and aggregates that decouple capabilities from surfaces. It owns no behavior; features read and write these shapes through their own capabilities.

## Data Requirements

### FR-Shared-001: Define Core Taxonomy and Value Objects

| Type | Description |
| --- | --- |
| Value object | Domain type shared by all features |

### FR-Shared-002: Define Unified Error Categories and Events

| Type | Description |
| --- | --- |
| Value object | Domain type shared by all features |

### FR-Shared-003: Define Protocols and Utility Functions

| Type | Description |
| --- | --- |
| Value object | Domain type shared by all features |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
