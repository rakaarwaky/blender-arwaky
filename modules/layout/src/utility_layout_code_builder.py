"""Layout utility: stateless validation and Blender Python code builders."""

from __future__ import annotations

import math

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_layout_constant import (
    CLEANUP_SCOPES,
    MAX_COLLECTION_NAME_LENGTH,
    MAX_INSPECTION_LIMIT,
    MAX_SPLIT_FACTOR,
    MAX_VIEW_DISTANCE,
    MIN_COLLECTION_NAME_LENGTH,
    MIN_INSPECTION_LIMIT,
    MIN_SPLIT_FACTOR,
    MIN_VIEW_DISTANCE,
    PROTECTED_OBJECT_TYPES,
    VALID_DETAIL_LEVELS,
    VALID_SHADING_MODES,
    VALID_SPACE_TYPES,
    VALID_SPLIT_DIRECTIONS,
    VALID_VIEW_PERSPECTIVES,
    VALID_WORKSPACES,
)
from .taxonomy_layout_error import LayoutValidationError
from .taxonomy_layout_vo import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    ObjectDeletionRequestVO,
    SceneCleanupRequestVO,
    SceneInspectionRequestVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
)


def validate_inspection_limit(limit: int) -> int:
    """Validate bounded scene inspection limit (1..1000)."""
    if (
        isinstance(limit, bool)
        or not isinstance(limit, int)
        or not (MIN_INSPECTION_LIMIT <= limit <= MAX_INSPECTION_LIMIT)
    ):
        raise LayoutValidationError(
            f"limit must be between {MIN_INSPECTION_LIMIT} and {MAX_INSPECTION_LIMIT}, got {limit}"
        )
    return limit


def validate_collection_name(name: str) -> str:
    """Validate collection name length (1..128)."""
    cleaned = str(name).strip()
    if not (MIN_COLLECTION_NAME_LENGTH <= len(cleaned) <= MAX_COLLECTION_NAME_LENGTH):
        raise LayoutValidationError(
            f"collection_name must be {MIN_COLLECTION_NAME_LENGTH}..{MAX_COLLECTION_NAME_LENGTH} characters"
        )
    return cleaned


def validate_finite_vec3(vec: tuple[float, float, float], label: str) -> tuple[float, float, float]:
    """Validate that a 3D vector has 3 finite numeric components."""
    if len(vec) != 3:
        raise LayoutValidationError(f"{label} must have exactly 3 components")
    result: list[float] = []
    for idx, val in enumerate(vec):
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
            raise LayoutValidationError(f"{label}[{idx}] must be a finite number, got {val!r}")
        result.append(float(val))
    return (result[0], result[1], result[2])


def validate_cleanup_scope(scope: str) -> str:
    """Validate cleanup scope against allowlist."""
    if scope not in CLEANUP_SCOPES:
        raise LayoutValidationError(f"Unsupported cleanup scope {scope!r}; expected one of {sorted(CLEANUP_SCOPES)}")
    return scope


def validate_workspace_name(workspace_name: str | None) -> str:
    """Validate workspace name against allowlist."""
    if not workspace_name or workspace_name not in VALID_WORKSPACES:
        raise LayoutValidationError(
            f"Unsupported workspace_name {workspace_name!r}; expected one of {sorted(VALID_WORKSPACES)}"
        )
    return workspace_name


def validate_space_type(space_type: str | None) -> str:
    """Validate editor space type against allowlist."""
    if not space_type or space_type not in VALID_SPACE_TYPES:
        raise LayoutValidationError(
            f"Unsupported space_type {space_type!r}; expected one of {sorted(VALID_SPACE_TYPES)}"
        )
    return space_type


def validate_split_params(direction: str, factor: float) -> tuple[str, float]:
    """Validate area split direction and factor (0.1..0.9)."""
    if direction not in VALID_SPLIT_DIRECTIONS:
        raise LayoutValidationError(
            f"Unsupported split_direction {direction!r}; expected one of {sorted(VALID_SPLIT_DIRECTIONS)}"
        )
    if isinstance(factor, bool) or not isinstance(factor, (int, float)) or not math.isfinite(float(factor)):
        raise LayoutValidationError(f"split_factor must be finite, got {factor!r}")
    fval = float(factor)
    if not (MIN_SPLIT_FACTOR <= fval <= MAX_SPLIT_FACTOR):
        raise LayoutValidationError(
            f"split_factor must be between {MIN_SPLIT_FACTOR} and {MAX_SPLIT_FACTOR}, got {factor}"
        )
    return direction, fval


def validate_shading_mode(mode: str | None) -> str:
    """Validate viewport shading mode against allowlist."""
    if not mode or mode not in VALID_SHADING_MODES:
        raise LayoutValidationError(f"Unsupported shading_mode {mode!r}; expected one of {sorted(VALID_SHADING_MODES)}")
    return mode


def validate_viewport_view(request: ViewportNavigationRequestVO) -> None:
    """Validate viewport perspective, location, and distance."""
    if request.view_perspective is not None and request.view_perspective not in VALID_VIEW_PERSPECTIVES:
        raise LayoutValidationError(
            f"Unsupported view_perspective {request.view_perspective!r}; expected one of {sorted(VALID_VIEW_PERSPECTIVES)}"
        )
    if request.view_location is not None:
        validate_finite_vec3(request.view_location, "view_location")
    if request.view_distance is not None:
        if (
            isinstance(request.view_distance, bool)
            or not isinstance(request.view_distance, (int, float))
            or not math.isfinite(float(request.view_distance))
        ):
            raise LayoutValidationError(f"view_distance must be finite, got {request.view_distance!r}")
        dist = float(request.view_distance)
        if not (MIN_VIEW_DISTANCE <= dist <= MAX_VIEW_DISTANCE):
            raise LayoutValidationError(
                f"view_distance must be between {MIN_VIEW_DISTANCE} and {MAX_VIEW_DISTANCE}, got {dist}"
            )


def build_scene_info_code(request: SceneInspectionRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-001 scene inspection."""
    limit = validate_inspection_limit(request.limit)
    detail_level = str(request.detail_level or "standard").strip().lower()
    if detail_level not in VALID_DETAIL_LEVELS:
        raise LayoutValidationError(
            f"Unsupported detail_level {request.detail_level!r}; expected one of {sorted(VALID_DETAIL_LEVELS)}"
        )
    filter_type = request.filter_type
    include_hidden = bool(request.include_hidden)
    verbose = detail_level == "verbose"
    lines = [
        "import bpy, json",
        "scene = bpy.context.scene",
        f"limit = {limit!r}",
        f"filter_type = {filter_type!r}",
        f"include_hidden = {include_hidden!r}",
        f"verbose = {verbose!r}",
        "items = []",
        "for obj in scene.objects:",
        "    if not include_hidden and obj.hide_viewport:",
        "        continue",
        "    if filter_type and obj.type != filter_type:",
        "        continue",
        "    entry = {'name': obj.name, 'type': obj.type, 'location': list(obj.location)}",
        "    if verbose:",
        "        entry['rotation'] = [float(x) for x in obj.rotation_euler]",
        "        entry['scale'] = [float(x) for x in obj.scale]",
        "    items.append(entry)",
        "    if len(items) >= limit:",
        "        break",
        "result = {",
        "    'scene_name': scene.name,",
        "    'unit_scale': float(scene.unit_settings.scale_length),",
        "    'unit_system': str(scene.unit_settings.system),",
        "    'total_object_count': len(scene.objects),",
        "    'objects': items,",
        "    'collections': [c.name for c in bpy.data.collections],",
        "    'active_camera': scene.camera.name if scene.camera else None,",
        "}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_object_info_code(request: SceneInspectionRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-001 object inspection."""
    if not request.object_name or not str(request.object_name).strip():
        raise LayoutValidationError("object_name is required for get_object_info")
    obj_name = str(request.object_name).strip()
    lines = [
        "import bpy, json",
        f"obj = bpy.data.objects.get({obj_name!r})",
        "if obj is None:",
        f"    raise ValueError({f'Object not found: {obj_name}'!r})",
        "result = {",
        "    'name': obj.name,",
        "    'object_type': obj.type,",
        "    'location': [float(x) for x in obj.location],",
        "    'rotation': [float(x) for x in obj.rotation_euler],",
        "    'scale': [float(x) for x in obj.scale],",
        "    'dimensions': [float(x) for x in obj.dimensions],",
        "    'world_matrix': [[float(v) for v in row] for row in obj.matrix_world],",
        "    'parent': obj.parent.name if obj.parent else None,",
        "    'collections': [c.name for c in obj.users_collection],",
        "    'visible': bool(obj.visible_get()),",
        "}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_create_collection_code(request: CollectionHierarchyRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-002 collection creation."""
    col_name = validate_collection_name(request.collection_name)
    parent_col = request.parent_collection
    lines = [
        "import bpy, json",
        f"col_name = {col_name!r}",
        f"parent_name = {parent_col!r}",
        "col = bpy.data.collections.get(col_name) or bpy.data.collections.new(col_name)",
        "if parent_name:",
        "    parent = bpy.data.collections.get(parent_name)",
        "    if parent is None:",
        "        raise ValueError(f'Parent collection not found: {parent_name}')",
        "    if col.name not in parent.children:",
        "        parent.children.link(col)",
        "else:",
        "    scene_col = bpy.context.scene.collection",
        "    if col.name not in scene_col.children:",
        "        scene_col.children.link(col)",
        "result = {'changed': True, 'target_name': col.name, 'details': {'parent': parent_name}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_link_to_collection_code(request: CollectionHierarchyRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-002 linking/unlinking objects."""
    col_name = validate_collection_name(request.collection_name)
    names = list(request.object_names)
    if request.object_name and request.object_name not in names:
        names.append(request.object_name)
    if not names:
        raise LayoutValidationError("object_names must not be empty")
    lines = [
        "import bpy, json",
        f"col = bpy.data.collections.get({col_name!r})",
        "if col is None:",
        f"    raise ValueError({f'Collection not found: {col_name}'!r})",
        f"unlink = {bool(request.unlink)!r}",
        f"for name in {names!r}:",
        "    obj = bpy.data.objects.get(name)",
        "    if obj is None:",
        "        raise ValueError(f'Object not found: {name}')",
        "    if unlink:",
        "        if obj.name in col.objects:",
        "            col.objects.unlink(obj)",
        "    else:",
        "        if obj.name not in col.objects:",
        "            col.objects.link(obj)",
        f"result = {{'changed': True, 'target_name': {col_name!r}, 'details': {{'objects': {names!r}, 'unlink': unlink}}}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_set_parent_code(request: CollectionHierarchyRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-002 object parenting with cycle detection."""
    if not request.object_name or not str(request.object_name).strip():
        raise LayoutValidationError("object_name is required for set_parent")
    child_name = str(request.object_name).strip()
    parent_name = str(request.parent_object_name).strip() if request.parent_object_name else None
    if parent_name == child_name:
        raise LayoutValidationError(f"Cyclic parent-child relationship: {child_name} cannot parent itself")
    lines = [
        "import bpy, json",
        f"child = bpy.data.objects.get({child_name!r})",
        "if child is None:",
        f"    raise ValueError({f'Object not found: {child_name}'!r})",
        f"parent_name = {parent_name!r}",
        "if parent_name is None:",
        "    child.parent = None",
        "else:",
        "    parent = bpy.data.objects.get(parent_name)",
        "    if parent is None:",
        "        raise ValueError(f'Parent object not found: {parent_name}')",
        "    cursor = parent",
        "    while cursor is not None:",
        "        if cursor == child:",
        "            raise ValueError('Cyclic parent-child relationship detected')",
        "        cursor = cursor.parent",
        "    child.parent = parent",
        "result = {'changed': True, 'target_name': child.name, 'details': {'parent': parent_name}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_collection_visibility_code(request: CollectionHierarchyRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-002 collection visibility."""
    col_name = validate_collection_name(request.collection_name)
    lines = [
        "import bpy, json",
        f"col = bpy.data.collections.get({col_name!r})",
        "if col is None:",
        f"    raise ValueError({f'Collection not found: {col_name}'!r})",
        f"hide_vp = {request.hide_viewport!r}",
        f"hide_rd = {request.hide_render!r}",
        "if hide_vp is not None:",
        "    col.hide_viewport = bool(hide_vp)",
        "if hide_rd is not None:",
        "    col.hide_render = bool(hide_rd)",
        "result = {'changed': True, 'target_name': col.name, 'details': {'hide_viewport': col.hide_viewport, 'hide_render': col.hide_render}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_place_asset_code(request: AssetPlacementRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-003 asset placement."""
    if not request.asset_ref or not str(request.asset_ref).strip():
        raise LayoutValidationError("asset_ref is required")
    loc = validate_finite_vec3(request.location, "location")
    rot = validate_finite_vec3(request.rotation, "rotation")
    scl = validate_finite_vec3(request.scale, "scale")
    if any(v == 0.0 for v in scl):
        raise LayoutValidationError("scale components must be non-zero")
    asset_ref = str(request.asset_ref).strip()
    instance_name = request.instance_name
    col_name = request.collection_name
    linked = bool(request.linked)
    lines = [
        "import bpy, json",
        f"src = bpy.data.objects.get({asset_ref!r})",
        "if src is None:",
        f"    raise ValueError({f'Asset reference not found: {asset_ref}'!r})",
        f"linked = {linked!r}",
        f"instance_name = {instance_name!r}",
        "obj = src.copy()",
        "if not linked and src.data is not None:",
        "    obj.data = src.data.copy()",
        "if instance_name:",
        "    obj.name = instance_name",
        "bpy.context.scene.collection.objects.link(obj)",
        f"col_name = {col_name!r}",
        "if col_name:",
        "    col = bpy.data.collections.get(col_name) or bpy.data.collections.new(col_name)",
        "    if col.name not in bpy.context.scene.collection.children:",
        "        bpy.context.scene.collection.children.link(col)",
        "    if obj.name not in col.objects:",
        "        col.objects.link(obj)",
        f"obj.location = {loc!r}",
        f"obj.rotation_euler = {rot!r}",
        f"obj.scale = {scl!r}",
        "result = {'changed': True, 'target_name': obj.name, 'details': {'location': list(obj.location)}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_delete_object_code(request: ObjectDeletionRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-004 object deletion."""
    if not request.object_name or not str(request.object_name).strip():
        raise LayoutValidationError("object_name is required")
    obj_name = str(request.object_name).strip()
    force = bool(request.force)
    purge_data = bool(request.purge_data)
    protected_types = tuple(sorted(PROTECTED_OBJECT_TYPES))
    lines = [
        "import bpy, json",
        f"obj = bpy.data.objects.get({obj_name!r})",
        "if obj is None:",
        f"    raise ValueError({f'Object not found: {obj_name}'!r})",
        f"force = {force!r}",
        f"if not force and obj.type in {protected_types!r}:",
        "    raise ValueError(f'Protected object {obj.name} ({obj.type}) requires force=True')",
        "data_block = obj.data",
        "bpy.data.objects.remove(obj, do_unlink=True)",
        f"if {purge_data!r} and data_block is not None and getattr(data_block, 'users', 1) == 0:",
        "    bpy.data.orphans_purge()",
        f"result = {{'changed': True, 'target_name': {obj_name!r}, 'details': {{'purge_data': {purge_data!r}}}}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_cleanup_scene_code(request: SceneCleanupRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-005 scene cleanup."""
    scope = validate_cleanup_scope(request.scope)
    protected = tuple(request.protected_names)
    dry_run = bool(request.dry_run)
    force = bool(request.force)
    if scope == "ALL_UNPROTECTED" and not dry_run and not force:
        raise LayoutValidationError("cleanup_scene with scope='ALL_UNPROTECTED' and dry_run=False requires force=True")
    protected_types = tuple(sorted(PROTECTED_OBJECT_TYPES))
    lines = [
        "import bpy, json",
        f"scope = {scope!r}",
        f"protected = set({protected!r})",
        f"dry_run = {dry_run!r}",
        "candidates = []",
        "preserved = []",
        "if scope == 'ORPHANS':",
        "    candidates = [m.name for m in bpy.data.meshes if m.users == 0]",
        "    if not dry_run:",
        "        bpy.data.orphans_purge()",
        "elif scope == 'EMPTY_COLLECTIONS':",
        "    for col in list(bpy.data.collections):",
        "        if col.name in protected:",
        "            preserved.append(col.name)",
        "        elif len(col.objects) == 0 and len(col.children) == 0:",
        "            candidates.append(col.name)",
        "            if not dry_run:",
        "                bpy.data.collections.remove(col)",
        "else:",
        "    for obj in list(bpy.data.objects):",
        "        in_protected_col = any(c.name in protected for c in obj.users_collection)",
        f"        if obj.name in protected or in_protected_col or obj.type in {protected_types!r}:",
        "            preserved.append(obj.name)",
        "        else:",
        "            candidates.append(obj.name)",
        "            if not dry_run:",
        "                bpy.data.objects.remove(obj, do_unlink=True)",
        "result = {",
        "    'scope': scope,",
        "    'dry_run': dry_run,",
        "    'removed_count': 0 if dry_run else len(candidates),",
        "    'candidate_names': candidates,",
        "    'preserved_names': preserved,",
        "}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_set_workspace_code(request: WorkspaceLayoutRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-006 workspace switching."""
    ws_name = validate_workspace_name(request.workspace_name)
    lines = [
        "import bpy, json",
        "if bpy.context.window is None:",
        "    raise RuntimeError('Headless Blender session has no active GUI window')",
        f"ws = bpy.data.workspaces.get({ws_name!r})",
        "if ws is None:",
        f"    raise ValueError({f'Workspace not found: {ws_name}'!r})",
        "bpy.context.window.workspace = ws",
        "result = {'changed': True, 'target_name': ws.name, 'details': {'workspace': ws.name}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_set_area_space_code(request: WorkspaceLayoutRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-006 screen area space switching."""
    space_type = validate_space_type(request.space_type)
    if request.area_index < 0:
        raise LayoutValidationError(f"area_index must be non-negative, got {request.area_index}")
    lines = [
        "import bpy, json",
        "screen = getattr(bpy.context, 'screen', None)",
        "if screen is None:",
        "    raise RuntimeError('Headless Blender session has no active screen')",
        f"idx = {request.area_index!r}",
        "if idx >= len(screen.areas):",
        "    raise ValueError(f'area_index out of range: {idx}')",
        "area = screen.areas[idx]",
        f"area.type = {space_type!r}",
        f"result = {{'changed': True, 'target_name': {space_type!r}, 'details': {{'area_index': idx, 'space_type': area.type}}}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_split_area_code(request: WorkspaceLayoutRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-006 screen area split."""
    direction, factor = validate_split_params(request.split_direction, request.split_factor)
    if request.area_index < 0:
        raise LayoutValidationError(f"area_index must be non-negative, got {request.area_index}")
    lines = [
        "import bpy, json",
        "screen = getattr(bpy.context, 'screen', None)",
        "if screen is None:",
        "    raise RuntimeError('Headless Blender session has no active screen')",
        f"idx = {request.area_index!r}",
        "if idx >= len(screen.areas):",
        "    raise ValueError(f'area_index out of range: {idx}')",
        "area = screen.areas[idx]",
        "with bpy.context.temp_override(area=area):",
        f"    bpy.ops.screen.area_split(direction={direction!r}, factor={factor!r})",
        f"result = {{'changed': True, 'target_name': str(idx), 'details': {{'direction': {direction!r}, 'factor': {factor!r}}}}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_set_viewport_shading_code(request: ViewportNavigationRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-007 viewport shading mode."""
    mode = validate_shading_mode(request.shading_mode)
    lines = [
        "import bpy, json",
        "screen = getattr(bpy.context, 'screen', None)",
        "areas = [a for a in screen.areas if a.type == 'VIEW_3D'] if screen else []",
        "if not areas:",
        "    raise RuntimeError('No VIEW_3D area present in current screen')",
        "space = areas[0].spaces.active",
        f"space.shading.type = {mode!r}",
        f"result = {{'changed': True, 'target_name': 'VIEW_3D', 'details': {{'shading_mode': {mode!r}}}}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_frame_viewport_code(request: ViewportNavigationRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-007 viewport framing."""
    target = request.frame_target
    view_all = bool(request.view_all)
    lines = [
        "import bpy, json",
        "screen = getattr(bpy.context, 'screen', None)",
        "areas = [a for a in screen.areas if a.type == 'VIEW_3D'] if screen else []",
        "if not areas:",
        "    raise RuntimeError('No VIEW_3D area present in current screen')",
        "area = areas[0]",
        "region = next((r for r in area.regions if r.type == 'WINDOW'), None)",
        f"target_name = {target!r}",
        f"view_all = {view_all!r}",
        "if target_name:",
        "    obj = bpy.data.objects.get(target_name)",
        "    if obj is None:",
        "        raise ValueError(f'Frame target not found: {target_name}')",
        "    prev_selected = [o for o in bpy.context.view_layer.objects if o.select_get()]",
        "    prev_active = bpy.context.view_layer.objects.active",
        "    try:",
        "        bpy.ops.object.select_all(action='DESELECT')",
        "        obj.select_set(True)",
        "        bpy.context.view_layer.objects.active = obj",
        "        with bpy.context.temp_override(area=area, region=region):",
        "            bpy.ops.view3d.view_selected()",
        "    finally:",
        "        bpy.ops.object.select_all(action='DESELECT')",
        "        for prev_obj in prev_selected:",
        "            prev_obj.select_set(True)",
        "        bpy.context.view_layer.objects.active = prev_active",
        "else:",
        "    with bpy.context.temp_override(area=area, region=region):",
        "        if view_all:",
        "            bpy.ops.view3d.view_all()",
        "        else:",
        "            bpy.ops.view3d.view_selected()",
        "result = {'changed': True, 'target_name': target_name or 'SCENE', 'details': {'view_all': view_all}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))


def build_set_viewport_view_code(request: ViewportNavigationRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Layout-007 viewport view settings."""
    validate_viewport_view(request)
    lines = [
        "import bpy, json",
        "screen = getattr(bpy.context, 'screen', None)",
        "areas = [a for a in screen.areas if a.type == 'VIEW_3D'] if screen else []",
        "if not areas:",
        "    raise RuntimeError('No VIEW_3D area present in current screen')",
        "rv3d = areas[0].spaces.active.region_3d",
        f"perspective = {request.view_perspective!r}",
        f"view_location = {request.view_location!r}",
        f"view_distance = {request.view_distance!r}",
        "if perspective is not None:",
        "    rv3d.view_perspective = perspective",
        "if view_location is not None:",
        "    rv3d.view_location = view_location",
        "if view_distance is not None:",
        "    rv3d.view_distance = float(view_distance)",
        "result = {'changed': True, 'target_name': 'VIEW_3D', 'details': {'view_perspective': rv3d.view_perspective}}",
        "print(json.dumps(result))",
    ]
    return PythonCode("\n".join(lines))
