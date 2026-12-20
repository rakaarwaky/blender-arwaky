# FRD — Object

## Feature Overview

The Object feature is the single authority for single-object technical operations, invoked by the Dispatcher and MCP/CLI surfaces through `ObjectOrchestrator` and delegating Blender execution to the Gateway. It places assets, creates primitives, transforms, assigns materials, manages modifiers, deletes objects, and inspects object state across seven capability subsystems—bulk scene decisions belong to the Scene feature.

## Functional Requirements

### FR-Object-001: Asset Placement

**Description:** Position an existing scene object or imported asset at a validated target transform (`bpy.ops.wm.append`, `bpy.ops.wm.link`, `bpy.data.collections`, `Object` placement).

#### Business Logic
- Resolve `asset_id` (existing `Object` ref or local/asset-library file path) against `bpy.data.objects` or `IValidatePathProtocol` (read access) before any mutation.
- Apply bounded target location (`-100000..100000`), rotation (quaternion or Euler, finite), and positive `scale` (`0.0001..100000`).
- Link the object into a validated `collection_name` (defaulting to the active scene's active collection) and set `hide_render`/`hide_viewport` flags.

#### Edge Cases
- `asset_id` references a non-existent object and no file path is supplied: raise `ValueError` naming the unresolved ref.
- Local file does not exist or fails security validation: raise `ValueError`/`RuntimeError` before linking.
- Target collection does not exist: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PlaceAssetVO` (asset id, file path, target location/rotation/scale, collection name, visibility flags, correlation_id) |
| **Output** | `PlaceAssetVO` with `success`, `resolved_object_ref`, `message` |
| **Protocol** | `IPlaceAssetProtocol` |
| **Method** | `place_asset` |
| **Event** | `object.asset_placed` |
| **Error** | `ValueError` for unresolved ref or missing file; `RuntimeError` on security/gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing object `Cube` in scene | Caller invokes `place_asset(asset_id="Cube", location=(1,2,3))` | `Cube.location` equals `(1,2,3)`, `success=True` |
| Local `.blend` file path | Caller invokes `place_asset(file_path=".../chair.blend")` | Asset is linked into target collection and `resolved_object_ref` returned |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Asset resolution accuracy | 100% |
| Out-of-bounds transform rejection rate | 100% |

### FR-Object-002: Primitive Creation

**Description:** Spawn a basic geometric or scene primitive at a validated location (`bpy.ops.mesh.primitive_*_add`, `bpy.ops.object.add`).

#### Business Logic
- Validate `primitive_type` against `VALID_PRIMITIVES` (`CUBE`, `UV_SPHERE`, `ICO_SPHERE`, `CYLINDER`, `CONE`, `TORUS`, `PLANE`, `METABALL`, `MESH_EMPTY`, `EMPTY`, `LIGHT`, `CAMERA`, `SPEAKER`, `TEXT`, `FONT`, `ARMATURE`, `LATTICE`, `CURVE`, `POINTCLOUD`, `VOLUME`).
- Enforce bounded dimensions (`size` `0.001..1000`) and finite location (`-100000..100000`).
- Create the primitive via `bpy.ops.object.add(type=..., location=...)` and return the newly created `Object` ref.

#### Edge Cases
- Unsupported `primitive_type` (case-insensitive after normalization): raise `ValueError`.
- `size <= 0` or non-finite location: reject with `ValueError`.
- Duplicate name collision on `EMPTY`/`LIGHT`: auto-append numeric suffix and flag `name_deduplicated` in result.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `CreatePrimitiveVO` (primitive type, name, location, size, correlation_id) |
| **Output** | `CreatePrimitiveVO` with `success`, `created_object_ref`, `name_deduplicated`, `message` |
| **Protocol** | `ICreatePrimitiveProtocol` |
| **Method** | `create_primitive` |
| **Event** | `object.primitive_created` |
| **Error** | `ValueError` for unsupported type or invalid dimensions; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Empty scene | Caller invokes `create_primitive(primitive_type="UV_SPHERE", location=(0,0,0))` | New `Object` ref returned, `created_object_ref` non-empty |
| Any scene | Caller passes `primitive_type="UNKNOWN"` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Primitive creation latency | <= 500ms |
| Unsupported type rejection rate | 100% |

### FR-Object-003: Object Transform

**Description:** Modify an object's location, rotation, scale, and origin state (`bpy.ops.object.transform_apply`, `bpy.ops.object.location_clear`, `rotation_clear`, `scale_clear`, `bpy.ops.object.origin_set`).

#### Business Logic
- Validate target `object_name` exists in `bpy.data.objects` before mutating.
- Support bounded location (`-100000..100000`), rotation (finite quaternion or Euler), and positive scale (`0.0001..100000`).
- Support clearing individual transform components and re-anchoring origin via `origin_set` with bounded `origin_type` (`GEOMETER`, `BOUNDS`, `POINTER`, `MEDIAN`, `ACTIVE_ELEMENT`).

#### Edge Cases
- Target object does not exist: raise `ValueError` naming the object.
- Non-finite rotation or `scale <= 0`: reject with `ValueError`.
- `transform_apply` with no components selected: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SetObjectTransformVO` (object name, location, rotation, scale, apply flags, origin type, correlation_id) |
| **Output** | `SetObjectTransformVO` with `success`, `final_location`, `final_rotation`, `final_scale`, `message` |
| **Protocol** | `ISetObjectTransformProtocol` |
| **Method** | `set_object_transform` |
| **Event** | `object.transform_set` |
| **Error** | `ValueError` for missing object or out-of-bounds transform; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing object `Cube` | Caller invokes `set_object_transform(location=(5,0,0))` | `Cube.location` equals `(5,0,0)` |
| Missing object name | Caller invokes `set_object_transform(object_name="Ghost")` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Transform mutation latency | <= 500ms |
| Missing-object rejection rate | 100% |

### FR-Object-004: Material Slot

**Description:** Create, assign, copy, and remove object material slots (`bpy.ops.material.new`, `bpy.ops.material.copy`, `bpy.ops.material.paste`, `bpy.ops.object.material_slot_*`, `bpy.ops.object.drop_named_material`).

#### Business Logic
- Validate `material_name` (`1..128` chars) and `slot_index` (`1..256`) before mutating `Object.material_slots`.
- Support creating a missing `Material` data block idempotently and assigning it to a bounded slot index.
- Support copying a material to a validated source `object_name` via `bpy.ops.material.copy`, and removing slots via `material_slot_remove`.
- Support `drop_named_material` for applying a named material to selected faces without creating a new data block.

#### Edge Cases
- Target object does not exist or has fewer slots than `slot_index`: raise `ValueError`.
- Unsupported material name or empty slot operation: reject with `ValueError`.
- `material_name` exceeds `128` chars: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `SetMaterialVO` (object name, material name, slot index, copy source, operation, correlation_id) |
| **Output** | `SetMaterialVO` with `success`, `resolved_material_ref`, `applied_slot_index`, `message` |
| **Protocol** | `ISetMaterialProtocol` |
| **Method** | `set_material` |
| **Event** | `object.material_set` |
| **Error** | `ValueError` for invalid slot index, missing object, or oversized name; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object with material slots | Caller invokes `set_material(material_name="Red")` | Slot resolved, `applied_slot_index` returned |
| Object with 0 material slots | Caller requests `slot_index=5` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Material assignment latency | <= 500ms |
| Invalid slot rejection rate | 100% |

### FR-Object-005: Modifier

**Description:** Add, remove, update, duplicate, or apply object modifiers and multi-resolve levels (`bpy.ops.object.modifier_*`, `bpy.ops.object.multires_*`, `bpy.ops.object.modifier_add_node_group`).

#### Business Logic
- Validate `modifier_name` (`1..128` chars) and `modifier_type` against `VALID_MODIFIER_TYPES` (subset of `Bpy.types.Modifier` class names).
- Support adding, removing, moving (`modifier_move_up`/`down`), duplicating (`modifier_copy`), and activating modifiers (`modifier_set_active`).
- Support applying a modifier to the object (`modifier_apply`) and converting (`modifier_convert`).
- Support multi-resolve operations (`multires_subdivide`, `multires_unsubdivide`, `multires_rebuild_subdiv`, `multires_base_apply`) on objects with `MultiRes` modifiers.

#### Edge Cases
- Target object does not exist: raise `ValueError`.
- `modifier_type` unsupported (e.g., `ARMATURE` on a non-mesh object): reject with `ValueError`.
- `multires_*` invoked on an object without an active `MULTIRES` modifier: raise `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `ApplyModifierVO` (object name, modifier name, modifier type, operation, multi-resolve level, correlation_id) |
| **Output** | `ApplyModifierVO` with `success`, `resolved_modifier_ref`, `message` |
| **Protocol** | `IApplyModifierProtocol` |
| **Method** | `apply_modifier` |
| **Event** | `object.modifier_applied` |
| **Error** | `ValueError` for missing object, unsupported type, or invalid multi-resolve state; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object with active `SUBSURF` modifier | Caller invokes `apply_modifier(operation="apply")` | Modifier is applied to mesh data, `success=True` |
| Non-mesh object | Caller requests `modifier_type="BEVEL"` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Modifier mutation latency | <= 1s |
| Unsupported type rejection rate | 100% |

### FR-Object-006: Object Deletion

**Description:** Remove a validated object from the scene with protection checks (`bpy.ops.object.delete`, `bpy.data.objects`).

#### Business Logic
- Validate target `object_name` exists in `bpy.data.objects` before deletion.
- Enforce protection flags: refuse deletion of the active scene camera, active render camera, or objects referenced by active constraints/modifiers when `allow_referenced=False` (default `True`).
- Support `delete_mode` (`OBJECT`, `LINKED`, `LOOSE` for mesh data) and `use_global_unlink` to detach data blocks cleanly.

#### Edge Cases
- Target object does not exist: raise `ValueError` naming the object.
- `allow_referenced=False` and the object is referenced by a `Constraint` or `Modifier`: reject with `ValueError` listing the referencing refs.
- `delete_mode="LOOSE"` on a non-mesh object: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `DeleteObjectVO` (object name, delete mode, use global unlink, allow referenced, correlation_id) |
| **Output** | `DeleteObjectVO` with `success`, `deleted_refs`, `message` |
| **Protocol** | `IDeleteObjectProtocol` |
| **Method** | `delete_object` |
| **Event** | `object.deleted` |
| **Error** | `ValueError` for missing object, protected ref, or invalid delete mode; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing object `Cube` | Caller invokes `delete_object(object_name="Cube")` | `Cube` is removed from `bpy.data.objects`, `success=True` |
| Object referenced by constraint, `allow_referenced=False` | Caller invokes `delete_object` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Deletion latency | <= 500ms |
| Protected-ref rejection rate | 100% |

### FR-Object-007: Object Inspection

**Description:** Return detailed metadata and state for a single object (`bpy.data.objects`, `Object`, `ObjectBase`, `ObjectDisplay`, `ObjectConstraints`, `ObjectModifiers`).

#### Business Logic
- Validate `object_name` and return bounded fields: `name`, `type`, `location`, `rotation_euler`, `scale`, `dimensions`, `parent`, `collection` membership (`<= 64` entries), `modifiers` (`<= 64`), `constraints` (`<= 64`), `material_slots` names, `hide_render`, `hide_viewport`, `active`, and `selected`.
- Cap `limit` (`1..1000`) for any per-element collection returned.
- Return `GetObjectInfoVO(not_found=False)` when object missing and `error_message` populated.

#### Edge Cases
- `object_name` not found in `bpy.data.objects`: return `GetObjectInfoVO(not_found=True, error_message="Object not found: <name>")` without raising.
- `limit` outside `1..1000`: reject with `ValueError` before querying.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `GetObjectInfoVO` (object name, limit, correlation_id) |
| **Output** | `GetObjectInfoVO` with `success`, `not_found`, `object_ref`, `metadata` dict, `error_message` |
| **Protocol** | `IGetObjectInfoProtocol` |
| **Method** | `get_object_info` |
| **Event** | `object.inspected` |
| **Error** | `ValueError` for invalid limit; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Existing object `Cube` | Caller invokes `get_object_info(object_name="Cube")` | Full metadata dict returned, `success=True` |
| Missing object `Ghost` | Caller invokes `get_object_info(object_name="Ghost")` | `not_found=True`, `error_message` populated, no exception raised |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Inspection latency | <= 200ms |
| Not-found object soft-fail accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `ObjectOrchestrator` |
| Aggregate | `IObjectOperateAggregate` |
| Method | `place_asset`, `create_primitive`, `set_object_transform`, `set_material`, `apply_modifier`, `delete_object`, `get_object_info`, `execute` |
| Request | `PlaceAssetVO`, `CreatePrimitiveVO`, `SetObjectTransformVO`, `SetMaterialVO`, `ApplyModifierVO`, `DeleteObjectVO`, `GetObjectInfoVO` |
| Response | `PlaceAssetVO`, `CreatePrimitiveVO`, `SetObjectTransformVO`, `SetMaterialVO`, `ApplyModifierVO`, `DeleteObjectVO`, `GetObjectInfoVO`, `ObjectOperationResult` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
