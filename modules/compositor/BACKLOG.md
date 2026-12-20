# BACKLOG — compositor

## Progress Overview

Progress tracking for the compositor module. Entries mirror the eight domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Compositor-001: Input

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | Only `CompositorNodeRGB` is currently in the legacy executor allowlist; remaining 12 input nodes and metadata readers require `ICompositorInputProtocol` implementation |
| Updated | 2026-12-20 |

### FR-Compositor-002: Output

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | `CompositorNodeViewer` is in the legacy allowlist without configuration; `CompositorNodeOutputFile` and `NodeCompositorFileOutputItem` require `ICompositorOutputProtocol` |
| Updated | 2026-12-20 |

### FR-Compositor-003: Color

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | Legacy `CompositorNodeMixRGB` exists in allowlist; full 21 color grading and color space node set requires `ICompositorColorProtocol` |
| Updated | 2026-12-20 |

### FR-Compositor-004: FX

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | Only `CompositorNodeBlur` is in the legacy allowlist; remaining 16 filter/blur/glare/denoise nodes require `ICompositorFxProtocol` |
| Updated | 2026-12-20 |

### FR-Compositor-005: Mask

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No mask data or keying/Cryptomatte nodes are implemented yet; requires `ICompositorMaskProtocol` |
| Updated | 2026-12-20 |

### FR-Compositor-006: Transform

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No transform, crop, lens distortion, or plane-track nodes are implemented yet; requires `ICompositorTransformProtocol` |
| Updated | 2026-12-20 |

### FR-Compositor-007: Graph

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Graph inspection (`inspect_nodes`), `use_nodes` toggle (`configure`), and socket linking (`set_link`) exist in `CompositorExecutor`; scene compositor effects and node group instantiation pending `ICompositorGraphProtocol` |
| Risk | `CompositorOrchestrator` currently injects single `IWaveFeatureProtocol` until subsystem protocols are split |
| Updated | 2026-12-20 |

### FR-Compositor-008: Routing

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No switch, split, view-switch, normal, or track-position routing nodes are implemented yet; requires `ICompositorRoutingProtocol` |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
