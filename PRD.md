# PRD — blender-arwaky
**Version:** 1.1.0
**Date:** 2026-12-14
## Project Overview
Blender artists and pipeline engineers lack a unified, programmable interface to control Blender remotely — for headless rendering, asset management, scene automation, and CI/CD integration. Existing solutions are either proprietary, Blender-version-locked, or require writing raw Python that bypasses safety guards. **blender-arwaky** solves this by providing an MCP (Model Context Protocol) server and CLI that expose every Blender capability through a secure, layered, AI-agent-friendly interface — from launching Blender and importing assets to rendering scenes and tracking background jobs — without ever exposing users to raw Blender Python API complexity or security risks.

---
## Goals
| Goal                            | Success Metric                                                                                                                   |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| **Remote Blender control**      | All core Blender operations (scene, object, render, asset, camera) executable via CLI and MCP without opening Blender GUI        |
| **Safety by default**           | Path traversal, code injection, and secret leakage prevented at architecture level — zero CVEs from delegated security layer    |
| **Background job tracking**     | Long-running renders and downloads report progress, support cancellation, and auto-cleanup without blocking the caller           |
| **Observability built-in**      | Health, metrics, audit, and structured logging available out of the box — no separate monitoring stack required                 |
| **AI-agent ready**              | Every capability accessible through MCP with identical semantics as CLI; no business logic in surface layers                     |
| **Deterministic configuration** | Settings resolved from file → env → defaults with strict schema validation; all features derive workspace root from one source |

---
### End-to-End Data Flow Diagram

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#ffffff', 'primaryBorderColor': '#000000', 'primaryTextColor': '#000000', 'lineColor': '#000000', 'secondaryColor': '#f0f0f0', 'tertiaryColor': '#ffffff', 'clusterBkg': '#ffffff', 'clusterBorder': '#000000', 'nodeBorder': '#000000', 'nodeTextColor': '#000000', 'edgeLabelBackground': '#ffffff', 'edgeLabelColor': '#000000'}}}%%
flowchart TB
    subgraph INNER["Inner Layer — Core Backbone"]
        Dispatcher[Dispatcher]
        Gateway[Gateway]
        Config[Config]
        Diagnostics[Diagnostics]
        Security[Security]
    end

    subgraph OUTER["Outer Layer — Feature Modules"]
        Launcher[Launcher]
        Asset[Asset]
        Object[Object]
        Scene[Scene]
        Render[Render]
        Job[Job]
        Telemetry[Telemetry]
    end

    subgraph EXTERNAL["External — Outside System Boundary"]
        CLI[CLI Terminal]
        MCP[MCP Server]
        Blender[Blender Process]
        FS[Filesystem]
        Providers[Asset Providers]
    end

    CLI -->|command| Dispatcher
    MCP -->|request| Dispatcher
    Dispatcher -->|validate + route| Gateway
    Dispatcher -->|background| Job
    Dispatcher -->|health/metrics| Diagnostics
    Gateway -->|transport| Blender
    Launcher -->|spawn/stop| Blender
    Gateway -->|liveness| Launcher

    Config -->|settings| Gateway
    Config -->|settings| Asset
    Config -->|settings| Security
    Config -->|settings| Job
    Config -->|settings| Diagnostics
    Config -->|workspace root| Launcher
    Config -->|workspace root| Render

    Security -->|path validation| Asset
    Security -->|code validation| Gateway
    Security -->|path validation| Render
    Security -->|path validation| Launcher
    Security -->|redaction rules| Diagnostics
    Security -->|redaction rules| CLI
    Security -->|redaction rules| MCP

    Asset -->|download + extract| FS
    Asset -->|search| Providers
    Asset -->|import via| Gateway
    Asset -->|large download| Job

    Render -->|render via| Gateway
    Render -->|background render| Job
    Render -->|HDRI file| Asset

    Object -->|command via| Gateway
    Scene -->|command via| Gateway
    Scene -->|delete via| Object

    Diagnostics -->|health probe| Launcher
    Diagnostics -->|health probe| Gateway
    Diagnostics -->|health probe| Config
    Diagnostics -->|health probe| Job
    Diagnostics -->|audit events| Security
    Diagnostics -->|structured logs| FS
    Diagnostics -->|snapshot| CLI
    Diagnostics -->|snapshot| MCP

    Config -->|consent + settings| Telemetry
    Security -->|redaction patterns| Telemetry
    Telemetry -->|lifecycle logs| Diagnostics
```
**blender-arwaky** consists of interconnected feature modules:


| Module          | Summary                                                                                                                                                                                  |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Config**      | Reads and validates settings from file, environment, and defaults. Provides immutable snapshot, workspace root, and redaction rules to all modules.                                      |
| **Security**    | Path validation, archive extraction safety, untrusted code validation, sensitive value redaction, and audit events. All other modules delegate security decisions here.                  |
| **Launcher**    | Finds, launches, and terminates the Blender process. Single authority for process lifecycle.                                                                                             |
| **Gateway**     | Transport layer to Blender (socket/pipe). Manages connection, heartbeat, reconnection, operation queue, and raw Python code execution.                                                   |
| **Dispatcher**  | Action catalog + routing. CLI and MCP never call domain modules directly — they submit requests to dispatcher, which validates, routes, and returns results in a standardized envelope. |
| **Object**      | Technical operations on 3D objects: create primitives, transform, material, modifier, delete, and inspect. One object per request. *Migrating to `Modeling` for geometric operations and `Shading` for material operations.*  |
| **Scene**       | Scene state inspection and bulk cleanup. Determines preservation policy (cameras, lights, protected) and delegates deletion execution to Object. *Migrating to `Layout` (scene assembly, collections, workspaces).* |
| **Modeling**    | Mesh editing and object-level creation: inspection, primitives, topology, cleanup, normals, transforms, modifiers, UVs, and vertex attributes. Consolidates legacy `object` and `mesh` geometric domains. |
| **Layout**      | Scene assembly, collection hierarchy, asset placement, object deletion/cleanup, and Blender workspace/viewport layout. Consolidates legacy `scene` domains. |
| **Sculpting**   | High-resolution digital sculpting: Sculpt Mode, brushes, Dynamic Topology, Multiresolution/Remesh, masks, and face sets. |
| **Texturing**   | Surface painting and image-map management: image data-blocks, texture/vertex/weight painting, procedural textures, UDIM tiles. |
| **Shading**     | Look-development materials: material data-blocks, object material slots, shader node graphs, BSDF parameters, and light linking. |
| **Render**      | Viewport screenshot, scene render, camera configuration (lens, framing, depth of field), and HDRI lighting. Long renders → Background Job.                                              |
| **Asset**       | Searches, downloads, extracts, and imports external assets (including HDRI) into Blender. Delegates path/archive security to Security module.                                            |
| **Job**         | Tracks background task lifecycle: create, progress, cancel, cleanup, capacity. Single authority for task records.                                                                        |
| **Diagnostics** | Observability: health composition, operational metrics, audit events, structured logging, and diagnostics snapshot. No other module computes its own health.                             |
| **CLI**         | Terminal interface. Parses input, routes to owning feature aggregate, renders results. Zero business logic.                                                                              |
| **MCP**         | Model Context Protocol interface. Every capability available in CLI is also available through MCP with identical semantics.                                                              |
| **Telemetry**   | Anonymous usage analytics (opt-in). Separate stream from diagnostics — never shares data, storage, or purpose.                                                                          |

---
## Non-Goals
- Raw Blender Python API exposure: users never receive raw `bpy` access; every operation goes through the validated dispatcher.
- Hosted SaaS delivery: Blender Arwaky is a local runtime. There is no hosted control plane, bundled LLM, or cloud execution.
- Complete operator coverage: not every Blender operator is wrapped; the canonical action catalog is deliberately bounded and governed.
## Target Users
- **Blender Artist / TD**: Needs to automate renders, import assets, and clean up scenes without leaving their editor or CI pipeline.
- **AI Agent Orchestrator**: An LLM or agent framework that controls Blender through MCP — needs predictable, safe, and well-documented capabilities.
- **Pipeline Engineer**: Integrates Blender into a larger studio pipeline — needs headless operation, job tracking, and structured output (JSON).

---
### Non-functional Requirements
| Area              | Requirement                                                                                                                                   |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **Security**      | All path/code/archive validation delegated to central Security feature. Redaction at ingestion for all outputs. Opt-in telemetry only.        |
| **Performance**   | Health probes bounded by timeout (one slow subsystem never stalls composition). Metrics pull-based at configured interval.                    |
| **Reliability**   | Gateway reconnects with backoff. Audit/log sink failure → fallback buffer, never blocks originating op. Background jobs survive disconnects. |
| **Portability**   | Cross-platform path handling. Blender version compatibility range configurable.                                                               |
| **Observability** | Structured logging, metrics, audit, and health snapshot available by default. No feature maintains private log format.                        |

---
## Scope

---

### In Scope

- Remote Blender control through MCP and CLI surfaces with identical semantics.
- The feature modules listed in Project Overview: Config, Security, Launcher, Gateway, Dispatcher, Object, Scene, Render, Asset, Job, Diagnostics, CLI, MCP, and Telemetry.
- Background job tracking with progress reporting, cancellation, and cleanup.
- Safety by default: path traversal, code injection, and secret leakage prevented at the architecture level.

---

### Out of Scope

- Direct manipulation of Blender files outside the dispatcher catalog.
- Multi-tenant hosting, authentication services, and cloud deployment.
- Bundled LLM inference; MCP clients bring their own models.

---

## Project Requirements
### PR-CONFIG-001: config
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | config operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P0 |
#### Proposed Solution

The config capability set is implemented in `modules/config/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for config through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-SECURITY-001: security
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | security operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P0 |
#### Proposed Solution

The security capability set is implemented in `modules/security/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for security through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-PLUGIN-001: plugin
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | plugin operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P0 |
#### Proposed Solution

The plugin capability set is implemented in `modules/plugin/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for plugin through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-JOB-001: job
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | job operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P0 |
#### Proposed Solution

The job capability set is implemented in `modules/job/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for job through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-LAUNCHER-001: launcher
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | launcher operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P1 |
#### Proposed Solution

The launcher capability set is implemented in `modules/launcher/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for launcher through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-DIAGNOSTICS-001: diagnostics
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | diagnostics operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P1 |
#### Proposed Solution

The diagnostics capability set is implemented in `modules/diagnostics/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for diagnostics through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-DISPATCHER-001: dispatcher
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | dispatcher operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P1 |
#### Proposed Solution

The dispatcher capability set is implemented in `modules/dispatcher/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for dispatcher through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-GATEWAY-001: gateway
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | gateway operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P1 |
#### Proposed Solution

The gateway capability set is implemented in `modules/gateway/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for gateway through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-OBJECT-001: object
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | object operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P2 |
#### Proposed Solution

The object capability set is implemented in `modules/object/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for object through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-SCENE-001: scene
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | scene operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P2 |
#### Proposed Solution

The scene capability set is implemented in `modules/scene/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for scene through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-ASSET-001: asset
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | asset operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P2 |
#### Proposed Solution

The asset capability set is implemented in `modules/asset/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for asset through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-RENDER-001: render
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | render operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P2 |
#### Proposed Solution

The render capability set is implemented in `modules/render/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for render through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-CLI-001: cli
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | cli operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P3 |
#### Proposed Solution

The cli capability set is implemented in `modules/cli/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for cli through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-MCP-001: mcp
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | mcp operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P3 |
#### Proposed Solution

The mcp capability set is implemented in `modules/mcp/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for mcp through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-ANIMATION-001: animation
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | animation operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The animation capability set is implemented in `modules/animation/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for animation through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-COMPOSITOR-001: compositor
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | compositor operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The compositor capability set is implemented in `modules/compositor/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for compositor through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-GEOMETRY_NODES-001: geometry_nodes
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | geometry_nodes operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The geometry_nodes capability set is implemented in `modules/geometry/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for geometry_nodes through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-MESH-001: mesh
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | mesh operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The mesh capability set is implemented in `modules/mesh/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for mesh through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-PHYSICS-001: physics
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | physics operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The physics capability set is implemented in `modules/physics/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for physics through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-RIGGING-001: rigging
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | rigging operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The rigging capability set is implemented in `modules/rigging/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for rigging through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-VSE-001: vse
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | vse operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The vse capability set is implemented in `modules/vse/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for vse through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-MODELING-001: modeling
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | modeling operations exposed through CLI and MCP | mesh and object geometry automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The modeling capability set is implemented in `modules/modeling/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for modeling through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-LAYOUT-001: layout
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | layout operations exposed through CLI and MCP | scene assembly, collection hierarchy, and workspace automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The layout capability set is implemented in `modules/layout/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for layout through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-SCULPTING-001: sculpting
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | sculpting operations exposed through CLI and MCP | digital sculpting, dyntopo, remeshing, and mask automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The sculpting capability set is implemented in `modules/sculpting/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for sculpting through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-TEXTURING-001: texturing
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | texturing operations exposed through CLI and MCP | image management, texture/vertex/weight painting, and UDIM automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The texturing capability set is implemented in `modules/texturing/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for texturing through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-SHADING-001: shading
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | shading operations exposed through CLI and MCP | material, shader node graph, BSDF, and light-linking automation runs without opening the Blender GUI | P4 |
#### Proposed Solution

The shading capability set is implemented in `modules/shading/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for shading through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### PR-TELEMETRY-001: telemetry
#### User Stories

| As a | I want | So that | Priority |
| --- | --- | --- | --- |
| Blender artist | telemetry operations exposed through CLI and MCP | scene automation runs without opening the Blender GUI | P5 |
#### Proposed Solution

The telemetry capability set is implemented in `modules/telemetry/` behind contract protocols and dispatched through the validated action catalog.
#### Main User Flow

1. The client calls the canonical action for telemetry through `execute_command` or the CLI.
2. The dispatcher validates and routes the request.
3. The result returns in the standardized envelope.
### Priority Order & Dependency Chain
To ensure stable incremental delivery, features are strictly prioritized based on the actual module dependency graph (`modules/*/src/`) so no lower-priority tier is imported by a higher-priority tier.

| Feature | Priority | Rationale & Dependency Chain | Risk if Delayed |
| --- | --- | --- | --- |
| **Shared Foundation** | **P0** | **Blocker.** Defines VOs, Errors, Events, Protocols. Zero internal deps; imported by all other modules. | Complete development paralysis. |
| **Config** | **P0** | **Blocker.** Depends only on `shared`. Provides workspace root, settings, and redaction rules to `dispatcher`, `asset`, and `mcp`. | Hardcoded paths, broken configuration. |
| **Security** | **P0** | **Blocker.** Depends only on `shared`. Path traversal and code injection guards delegated by `diagnostics`, `launcher`, `gateway`, `asset`, `render`, and `mcp`. | CVEs, remote code execution vulnerabilities. |
| **Plugin** | **P0** | **Blocker.** Zero internal deps. Imported directly by `cli` for dynamic plugin discovery and loading. | CLI cannot resolve plugin commands. |
| **Job** | **P0** | **Blocker.** Depends only on `shared`. Background task lifecycle imported by `dispatcher`, `asset`, `render`, `cli`, and `mcp`. | Blocking calls, broken dispatcher/surface wiring. |
| **Launcher** | **P1** | **Infrastructure.** Depends on `security` and `shared`. Spawns the Blender process required by `gateway` and `cli`. | System cannot start Blender. |
| **Diagnostics** | **P1** | **Infrastructure.** Depends only on `security`. Health, audit, and logging consumed by `mcp`. | Blind failures in MCP surface. |
| **Dispatcher** | **P1** | **Infrastructure.** Depends on `config`, `job`, and `shared`. Validated routing catalog required by `cli` and `mcp`. | Surfaces cannot route commands. |
| **Gateway** | **P1** | **Infrastructure.** Depends on `launcher`, `security`, and `shared`. Transport layer required by `scene`, `asset`, and `render`. | No Blender interaction possible. |
| **Object** | **P2** | **Core Domain.** Depends on `shared`. Core 3D object manipulation. | Cannot modify or inspect 3D objects. |
| **Scene** | **P2** | **Core Domain.** Depends on `gateway` and `shared`. Scene inspection and cleanup; consumed by `mcp`. | Cannot inspect or clean up scenes. |
| **Asset** | **P2** | **Core Domain.** Depends on `config`, `gateway`, `job`, `security`, and `shared`. Import/Export/HDRI; consumed by `cli` and `mcp`. | Empty scenes, manual file management. |
| **Render** | **P2** | **Core Domain.** Depends on `gateway`, `job`, `security`, and `shared`. Image and viewport rendering. | No visual output or verification. |
| **CLI** | **P3** | **Surface.** Depends on `asset`, `dispatcher`, `job`, `launcher`, `plugin`, and `shared`. Terminal interface built once infra and core domains are ready. | No terminal interaction. |
| **MCP** | **P3** | **Surface.** Depends on `asset`, `config`, `diagnostics`, `dispatcher`, `job`, `scene`, `security`, and `shared`. Agent interface built atop infra and core domains. | No AI-agent integration. |
| **Advanced Domains** | **P4** | **Enhancement.** `animation`, `compositor`, `geometry`, `mesh`, `physics`, `rigging`, `vse` (each depends only on `shared`). Can be built iteratively or in parallel. | Limited to basic static scene assembly. |
| **Telemetry** | **P5** | **Optional.** Depends only on `shared`. Anonymous opt-in analytics with zero impact on core functionality. | Lack of product usage insights. |

---
### Open Questions / Risks
- **Blender addon dependency**: Gateway requires a Blender-side bridge addon — version compatibility must be maintained across Blender releases.
- **MCP protocol stability**: MCP is evolving — the server layer may need adaptation as the protocol specification changes.
- **Headless rendering limitations**: Some Blender features (viewport preview, certain modifiers, and editor-specific undo/redo history) may not be available in headless mode. CLI/MCP surfaces must gracefully handle `unavailable` states without treating them as fatal crashes.
- **Export Logic Ownership**: CLI maps `export-model` to Asset, but export is technically a scene/object serialization task. Needs strict boundary enforcement in the Gateway addon.
## Reference
| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](PRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](ARCHITECTURE.md) |
