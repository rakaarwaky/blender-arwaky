# FRD — Shading

## Feature Overview

The Shading feature sits in the look-development stage of the animation pipeline, covering material data-block management, object material slots, shader node graphs, surface BSDF configuration, and light linking (`Material`, `ShaderNodeTree`, `ShaderNode*`, `bpy.ops.material.*`, `LightLinking`). It operates through `ShadingOrchestrator` without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Shading-001: Material Management

**Description:** Create, duplicate, inspect, and delete material data-blocks (`Material`, `bpy.data.materials`, `bpy.ops.material.new`, `copy`, `paste`).

#### Business Logic
- Create named `Material` data-blocks (`1..128` chars) with `use_nodes=True` enabled by default.
- List materials within bounded `limit` (`1..1000`) and duplicate or remove unreferenced materials safely.

#### Edge Cases
- Material name is empty or exceeds `128` chars: reject with `ValueError`.
- Duplicating or deleting a non-existent material: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MaterialManagementRequestVO` (material name, source name, operation, `limit`) |
| **Output** | `MaterialStateVO` or `ShadingMutationVO` |
| **Protocol** | `IShadingMaterialProtocol` |
| **Method** | `create_material`, `duplicate_material`, `delete_material`, `list_materials` |
| **Event** | `shading.material.updated` |
| **Error** | `ValueError` for invalid name or missing material; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty material list | Caller invokes `create_material("BrushedMetal")` | `BrushedMetal` created with `use_nodes=True` |
| Any session | Caller invokes `duplicate_material("Missing")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Material mutation latency | <= 150ms |
| Missing ref rejection rate | 100% |

### FR-Shading-002: Material Slot

**Description:** Assign, replace, and manage object material slots and face-level material indices (`Object.material_slots`, `MaterialSlot`).

#### Business Logic
- Validate target object supports materials (`MESH`, `CURVE`, `SURFACE`, `FONT`, `META`) and target `Material` exists in `bpy.data.materials`.
- Assign material to a bounded `slot_index` (`0..1024`) or append a new slot and optionally assign to selected polygon faces.

#### Edge Cases
- Target object does not support materials (e.g. `CAMERA` or `EMPTY`): raise `ValueError`.
- `slot_index` negative or exceeds `1024`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `MaterialSlotRequestVO` (object name, material name, `slot_index`, face indices) |
| **Output** | `ShadingMutationVO` with slot assignment state |
| **Protocol** | `IShadingSlotProtocol` |
| **Method** | `set_material`, `add_material_slot`, `assign_material_to_faces` |
| **Event** | `shading.slot.updated` |
| **Error** | `ValueError` for unsupported object, missing material, or invalid slot index; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh `Cube` and material `Red` | Caller invokes `set_material("Cube", "Red", slot_index=0)` | `Red` assigned to slot `0` of `Cube` |
| Camera `Cam` | Caller invokes `set_material("Cam", "Red")` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Slot assignment latency | <= 150ms |
| Object-type validation accuracy | 100% |

### FR-Shading-003: Shader Node Graph

**Description:** Create, configure, link, and remove nodes inside a material's `ShaderNodeTree` (`ShaderNodeTree`, `ShaderNode`, `NodeLink`).

#### Business Logic
- Validate target `Material` has `use_nodes=True` and enforce bounded node/link counts (`<= 512` nodes per graph).
- Validate node `bl_idname` against the `ShaderNode*` allowlist before creating nodes or linking sockets (`from_node`, `from_socket`, `to_node`, `to_socket`).
- Support inspecting the current shader node graph within bounded `limit`.

#### Edge Cases
- Node `bl_idname` not in `ShaderNode*` allowlist: reject with `ValueError`.
- Socket name does not exist on source or target node: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ShaderGraphRequestVO` (material name, node specs, link specs, operation) |
| **Output** | `ShaderGraphStateVO` or `ShadingMutationVO` |
| **Protocol** | `IShadingGraphProtocol` |
| **Method** | `get_shader_graph`, `add_shader_node`, `link_shader_nodes`, `remove_shader_node` |
| **Event** | `shading.graph.updated` |
| **Error** | `ValueError` for invalid node type, missing socket, or missing material; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Material `Glass` with node tree | Caller invokes `add_shader_node("Glass", type="ShaderNodeTexImage")` | `ShaderNodeTexImage` node added |
| Material `Glass` | Caller passes `type="ArbitraryNode"` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Graph mutation latency | <= 200ms |
| Node allowlist enforcement rate | 100% |

### FR-Shading-004: Surface & BSDF

**Description:** Configure physically based surface, volume, and emission shader parameters (`ShaderNodeBsdfPrincipled`, `ShaderNodeBsdfGlass`, `ShaderNodeEmission`, `ShaderNodeMixShader`, `ShaderNodeOutputMaterial`).

#### Business Logic
- Validate scalar parameters within physical bounds (`metallic` `0.0..1.0`, `roughness` `0.0..1.0`, `ior` `1.0..3.0`, `transmission_weight` `0.0..1.0`, `emission_strength` `0.0..10000.0`) and finite RGBA colors (`0.0..1.0`).
- Apply parameters directly to the Principled BSDF or active surface shader node on the target material.

#### Edge Cases
- `roughness` or `metallic` outside `0.0..1.0` or `ior < 1.0`: reject with `ValueError`.
- Target material has no surface BSDF node: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SurfaceBsdfRequestVO` (material name, base color, metallic, roughness, ior, transmission, emission color/strength) |
| **Output** | `ShadingMutationVO` with updated BSDF parameters |
| **Protocol** | `IShadingSurfaceProtocol` |
| **Method** | `configure_principled_bsdf`, `set_emission_shader` |
| **Event** | `shading.bsdf.updated` |
| **Error** | `ValueError` for out-of-bounds physical parameters; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Material `Chrome` with Principled BSDF | Caller invokes `configure_principled_bsdf("Chrome", metallic=1.0, roughness=0.05)` | Metallic set to `1.0` and roughness to `0.05` |
| Material `Chrome` | Caller passes `roughness=1.5` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| BSDF parameter update latency | <= 150ms |
| Physical bounds rejection rate | 100% |

### FR-Shading-005: Light Linking

**Description:** Configure per-object and per-collection receiver/blocker light-linking collections (`Object.light_linking`, `CollectionLightLinking`).

#### Business Logic
- Validate target light object (`LIGHT` type) and receiver/blocker collection or object references exist in `bpy.data`.
- Support adding/removing receiver or blocker entries with `link_state` enum (`INCLUDE`, `EXCLUDE`).

#### Edge Cases
- Target light object is not a `LIGHT`: raise `ValueError`.
- Invalid `link_state` enum: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `LightLinkingRequestVO` (light name, target name, role, `link_state`) |
| **Output** | `ShadingMutationVO` with light-linking state |
| **Protocol** | `IShadingLightLinkingProtocol` |
| **Method** | `set_light_linking`, `get_light_linking` |
| **Event** | `shading.light_linking.updated` |
| **Error** | `ValueError` for non-light object or invalid enum; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Light `KeyLight` and object `Hero` | Caller invokes `set_light_linking("KeyLight", "Hero", role="RECEIVER", state="INCLUDE")` | `Hero` added to `KeyLight` receiver linking |
| Mesh `Cube` as light | Caller invokes `set_light_linking("Cube", ...)` | Raises `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Light-linking mutation latency | <= 150ms |
| Non-light rejection rate | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `ShadingOrchestrator` |
| Aggregate | `IShadingAggregate` |
| Method | `create_material`, `duplicate_material`, `delete_material`, `list_materials`, `set_material`, `add_material_slot`, `assign_material_to_faces`, `get_shader_graph`, `add_shader_node`, `link_shader_nodes`, `remove_shader_node`, `configure_principled_bsdf`, `set_emission_shader`, `set_light_linking`, `get_light_linking`, `execute` |
| Request | `MaterialManagementRequestVO`, `MaterialSlotRequestVO`, `ShaderGraphRequestVO`, `SurfaceBsdfRequestVO`, `LightLinkingRequestVO` |
| Response | `MaterialStateVO`, `ShaderGraphStateVO`, `ShadingMutationVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
