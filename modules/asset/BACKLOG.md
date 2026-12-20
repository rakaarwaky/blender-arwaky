# BACKLOG — asset

## Progress Overview

Progress tracking for the asset module. Entries mirror the nine domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Asset-001: Provider Search

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IAssetSearchProtocol`, `IAssetProviderConnection`, and multi-provider search handlers implemented and tested |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-002: Asset Download

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IAssetDownloadProtocol` implemented with atomic cache writes, checksum verification, and background job delegation |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-003: Archive Extraction

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IAssetExtractProtocol` implemented with security traversal/size/entry limits and cleanup on failure |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-004: Scene Import

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IAssetImportProtocol` implemented with format detection, scale normalization, and duplicate handling |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-005: Provider Metadata

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `IAssetProviderProtocol` implemented for metadata normalization and provider capability inspection |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-006: Asset Marking

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-007: Asset Catalog

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-008: Library Link

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Asset-009: File Packing

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
