"""Build layout request VOs from flat CLI/MCP parameter dicts."""

from __future__ import annotations

from typing import Any

from modules.layout.src.taxonomy_layout_vo import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    ObjectDeletionRequestVO,
    SceneCleanupRequestVO,
    SceneInspectionRequestVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
)

_LAYOUT_CLEANUP_MODES = {"all": "ALL_UNPROTECTED", "objects": "EMPTY_COLLECTIONS", "meshes": "ORPHANS"}


def _clean_vec3(
    raw: object,
    default: tuple[float, float, float],
) -> tuple[float, float, float]:
    if isinstance(raw, (list, tuple)):
        values = tuple(float(value) for value in raw)
        if len(values) == 3:
            return values
    return default


def _optional_int(params: dict[str, object], key: str) -> int | None:
    value = params.get(key)
    if value is None:
        return None
    return int(str(value))


def _optional_float(params: dict[str, object], key: str) -> float | None:
    value = params.get(key)
    if value is None:
        return None
    return float(str(value))


def _optional_string(params: dict[str, object], key: str) -> str | None:
    value = params.get(key)
    return str(value) if value is not None else None


def _optional_bool(params: dict[str, object], key: str) -> bool | None:
    value = params.get(key)
    return bool(value) if value is not None else None


def _name(params: dict[str, object], keys: tuple[str, ...]) -> str:
    for key in keys:
        value = params.get(key)
        if value is not None:
            return str(value).strip()
    return ""


def _cleanup_scope(params: dict[str, object]) -> str | None:
    scope = params.get("scope")
    if scope is None:
        mode = params.get("mode")
        if mode is not None:
            scope = _LAYOUT_CLEANUP_MODES.get(str(mode), str(mode))
    return str(scope) if scope is not None else None


def _cleanup_protected(params: dict[str, object]) -> tuple[str, ...]:
    raw = params.get("protected_names", ())
    return tuple(str(name) for name in raw) if isinstance(raw, (list, tuple)) else ()


def build_get_scene_info_request(params: dict[str, object]) -> SceneInspectionRequestVO:
    kwargs: dict[str, Any] = {
        "filter_type": _optional_string(params, "filter_type"),
        "include_hidden": bool(params.get("include_hidden", False)),
        "detail_level": str(params.get("detail_level", "standard")),
    }
    limit = _optional_int(params, "limit")
    if limit is not None:
        kwargs["limit"] = limit
    return SceneInspectionRequestVO(**kwargs)


def build_get_object_info_request(params: dict[str, object]) -> SceneInspectionRequestVO:
    object_name = _name(params, ("object_name", "name"))
    if not object_name:
        raise ValueError("get_object_info requires --object-name")
    return SceneInspectionRequestVO(object_name=object_name)


def build_create_collection_request(params: dict[str, object]) -> CollectionHierarchyRequestVO:
    collection_name = _name(params, ("collection_name",))
    if not collection_name:
        raise ValueError("create_collection requires --collection-name")
    return CollectionHierarchyRequestVO(
        collection_name=collection_name,
        parent_collection=_optional_string(params, "parent_collection"),
    )


def build_link_to_collection_request(params: dict[str, object]) -> CollectionHierarchyRequestVO:
    collection_name = _name(params, ("collection_name",))
    if not collection_name:
        raise ValueError("link_to_collection requires --collection-name")
    raw_names = params.get("object_names", ())
    names = tuple(str(name) for name in raw_names) if isinstance(raw_names, (list, tuple)) else ()
    return CollectionHierarchyRequestVO(
        collection_name=collection_name,
        object_names=names,
        object_name=_optional_string(params, "object_name"),
        unlink=bool(params.get("unlink", False)),
    )


def build_set_parent_request(params: dict[str, object]) -> CollectionHierarchyRequestVO:
    object_name = _name(params, ("object_name",))
    if not object_name:
        raise ValueError("set_parent requires --object-name")
    return CollectionHierarchyRequestVO(
        object_name=object_name,
        parent_object_name=_optional_string(params, "parent_object_name"),
    )


def build_set_collection_visibility_request(params: dict[str, object]) -> CollectionHierarchyRequestVO:
    collection_name = _name(params, ("collection_name",))
    if not collection_name:
        raise ValueError("set_collection_visibility requires --collection-name")
    return CollectionHierarchyRequestVO(
        collection_name=collection_name,
        hide_viewport=_optional_bool(params, "hide_viewport"),
        hide_render=_optional_bool(params, "hide_render"),
    )


def build_place_asset_request(params: dict[str, object]) -> AssetPlacementRequestVO:
    asset_ref = _name(params, ("asset_ref", "asset_id", "name"))
    if not asset_ref:
        raise ValueError("place_asset requires --asset-ref")
    location = _clean_vec3(params.get("location", (0.0, 0.0, 0.0)), (0.0, 0.0, 0.0))
    rotation = _clean_vec3(params.get("rotation", (0.0, 0.0, 0.0)), (0.0, 0.0, 0.0))
    scale = _clean_vec3(params.get("scale", (1.0, 1.0, 1.0)), (1.0, 1.0, 1.0))
    return AssetPlacementRequestVO(
        asset_ref=asset_ref,
        instance_name=_optional_string(params, "instance_name"),
        collection_name=_optional_string(params, "collection_name"),
        location=location,
        rotation=rotation,
        scale=scale,
        linked=bool(params.get("linked", False)),
    )


def build_delete_object_request(params: dict[str, object]) -> ObjectDeletionRequestVO:
    object_name = _name(params, ("object_name", "name"))
    if not object_name:
        raise ValueError("delete_object requires --object-name")
    return ObjectDeletionRequestVO(
        object_name=object_name,
        purge_data=bool(params.get("purge_data", False)),
        force=bool(params.get("force", False)),
    )


def build_cleanup_scene_request(params: dict[str, object]) -> SceneCleanupRequestVO:
    kwargs: dict[str, Any] = {
        "protected_names": _cleanup_protected(params),
        "dry_run": bool(params.get("dry_run", True)),
        "force": bool(params.get("force", False)),
    }
    scope = _cleanup_scope(params)
    if scope is not None:
        kwargs["scope"] = scope
    return SceneCleanupRequestVO(**kwargs)


def build_set_workspace_request(params: dict[str, object]) -> WorkspaceLayoutRequestVO:
    workspace_name = _name(params, ("workspace_name",))
    if not workspace_name:
        raise ValueError("set_workspace requires --workspace-name")
    return WorkspaceLayoutRequestVO(workspace_name=workspace_name)


def build_set_area_space_request(params: dict[str, object]) -> WorkspaceLayoutRequestVO:
    space_type = _name(params, ("space_type",))
    if not space_type:
        raise ValueError("set_area_space requires --space-type")
    kwargs: dict[str, Any] = {"space_type": space_type}
    area_index = _optional_int(params, "area_index")
    if area_index is not None:
        kwargs["area_index"] = area_index
    return WorkspaceLayoutRequestVO(**kwargs)


def build_split_area_request(params: dict[str, object]) -> WorkspaceLayoutRequestVO:
    kwargs: dict[str, Any] = {}
    area_index = _optional_int(params, "area_index")
    if area_index is not None:
        kwargs["area_index"] = area_index
    split_direction = _optional_string(params, "split_direction")
    if split_direction is not None:
        kwargs["split_direction"] = split_direction
    split_factor = _optional_float(params, "split_factor")
    if split_factor is not None:
        kwargs["split_factor"] = split_factor
    return WorkspaceLayoutRequestVO(**kwargs)


def build_set_viewport_shading_request(params: dict[str, object]) -> ViewportNavigationRequestVO:
    shading_mode = _name(params, ("shading_mode",))
    if not shading_mode:
        raise ValueError("set_viewport_shading requires --shading-mode")
    return ViewportNavigationRequestVO(shading_mode=shading_mode)


def build_frame_viewport_request(params: dict[str, object]) -> ViewportNavigationRequestVO:
    return ViewportNavigationRequestVO(
        frame_target=_optional_string(params, "frame_target"),
        view_all=bool(params.get("view_all", False)),
    )


def build_set_viewport_view_request(params: dict[str, object]) -> ViewportNavigationRequestVO:
    raw_location = params.get("view_location")
    view_location = _clean_vec3(raw_location, (0.0, 0.0, 0.0)) if isinstance(raw_location, (list, tuple)) else None
    view_distance = _optional_float(params, "view_distance")
    return ViewportNavigationRequestVO(
        view_perspective=_optional_string(params, "view_perspective"),
        view_location=view_location,
        view_distance=view_distance,
    )


LAYOUT_REQUEST_BUILDERS = {
    "get_scene_info": build_get_scene_info_request,
    "get_object_info": build_get_object_info_request,
    "create_collection": build_create_collection_request,
    "link_to_collection": build_link_to_collection_request,
    "set_parent": build_set_parent_request,
    "set_collection_visibility": build_set_collection_visibility_request,
    "place_asset": build_place_asset_request,
    "delete_object": build_delete_object_request,
    "cleanup_scene": build_cleanup_scene_request,
    "set_workspace": build_set_workspace_request,
    "set_area_space": build_set_area_space_request,
    "split_area": build_split_area_request,
    "set_viewport_shading": build_set_viewport_shading_request,
    "frame_viewport": build_frame_viewport_request,
    "set_viewport_view": build_set_viewport_view_request,
}

# G-2: single source of truth mapping layout action names to ILayoutAggregate
# method names, shared by the CLI router and the MCP routing adapter so that
# new surfaces (or a third one) never re-declare the 15-entry dispatch table.
LAYOUT_METHOD_NAMES: dict[str, str] = {
    "get_scene_info": "get_scene_info",
    "get_object_info": "get_object_info",
    "create_collection": "create_collection",
    "link_to_collection": "link_to_collection",
    "set_parent": "set_parent",
    "set_collection_visibility": "set_collection_visibility",
    "place_asset": "place_asset",
    "delete_object": "delete_object",
    "cleanup_scene": "cleanup_scene",
    "set_workspace": "set_workspace",
    "set_area_space": "set_area_space",
    "split_area": "split_area",
    "set_viewport_shading": "set_viewport_shading",
    "frame_viewport": "frame_viewport",
    "set_viewport_view": "set_viewport_view",
}
