"""CLI utility: pure parameter normalization and dispatch table for rigging actions."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Coroutine
from dataclasses import asdict
from typing import Any

from modules.rigging.src.taxonomy_rigging_vo import (
    RiggingArmatureRequestVO,
    RiggingBoneCollectionRequestVO,
    RiggingConstraintRequestVO,
    RiggingDeformationRequestVO,
    RiggingPoseRequestVO,
    RiggingShapeKeyRequestVO,
)


def _opt_str(params: dict[str, object], key: str) -> str | None:
    value = params.get(key)
    return str(value) if value is not None else None


def _opt_int(params: dict[str, object], key: str) -> int | None:
    value = params.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{key} must be an integer")
    return int(value)


def _req_int(params: dict[str, object], key: str, default: int) -> int:
    value = _opt_int(params, key)
    return default if value is None else value


def _req_float(params: dict[str, object], key: str, default: float) -> float:
    value = params.get(key)
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{key} must be a number")
    return float(value)


def _opt_vec(params: dict[str, object], key: str) -> list[float] | None:
    raw = params.get(key)
    if raw is None:
        return None
    if not isinstance(raw, (list, tuple)):
        raise ValueError(f"{key} must be a sequence of numbers")
    result: list[float] = []
    for item in raw:
        if isinstance(item, bool) or not isinstance(item, (int, float, str)):
            raise ValueError(f"{key} elements must be numbers")
        result.append(float(item))
    return result


def _str_tuple(params: dict[str, object], key: str) -> tuple[str, ...]:
    raw = params.get(key)
    if not isinstance(raw, (list, tuple)):
        return ()
    return tuple(str(item) for item in raw)


def _inspect_armature(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.inspect_armature(str(params.get("object_name", "")), _req_int(params, "limit", 100))


def _create_armature(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.create_armature(
        RiggingArmatureRequestVO(
            armature_name=str(params.get("armature_name", "")),
            bone_name=_opt_str(params, "bone_name"),
            head=_opt_vec(params, "head"),
            tail=_opt_vec(params, "tail"),
            roll=_req_float(params, "roll", 0.0),
            use_deform=bool(params.get("use_deform", True)),
        )
    )


def _configure_edit_bone(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.configure_edit_bone(
        RiggingArmatureRequestVO(
            armature_name=str(params.get("armature_name", "")),
            operation=str(params.get("operation", "add")),
            bone_name=_opt_str(params, "bone_name"),
            new_bone_name=_opt_str(params, "new_bone_name"),
            parent_name=_opt_str(params, "parent_name"),
            head=_opt_vec(params, "head"),
            tail=_opt_vec(params, "tail"),
            roll=_req_float(params, "roll", 0.0),
            use_deform=bool(params.get("use_deform", True)),
            subdivide_cuts=_req_int(params, "subdivide_cuts", 1),
        )
    )


def _configure_bone_collection(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.configure_bone_collection(
        RiggingBoneCollectionRequestVO(
            armature_name=str(params.get("armature_name", "")),
            collection_name=str(params.get("collection_name", "")),
            operation=str(params.get("operation", "create")),
            new_collection_name=_opt_str(params, "new_collection_name"),
            is_visible=bool(params.get("is_visible", True)),
        )
    )


def _assign_bone_to_collection(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    bone_name = _opt_str(params, "bone_name")
    bone_names = _str_tuple(params, "bone_names")
    if not bone_name and not bone_names:
        raise ValueError("bone_name or bone_names is required")
    return rigging.assign_bone_to_collection(
        RiggingBoneCollectionRequestVO(
            armature_name=str(params.get("armature_name", "")),
            collection_name=str(params.get("collection_name", "")),
            bone_name=bone_name,
            bone_names=bone_names,
            assign=bool(params.get("assign", True)),
        )
    )


def _set_bone_color(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.set_bone_color(
        RiggingBoneCollectionRequestVO(
            armature_name=str(params.get("armature_name", "")),
            bone_name=_opt_str(params, "bone_name"),
            palette=str(params.get("palette", "DEFAULT")),
            custom_color=_opt_vec(params, "custom_color"),
        )
    )


def _set_pose_bone_transform(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.set_pose_bone_transform(
        RiggingPoseRequestVO(
            armature_name=str(params.get("armature_name", "")),
            bone_name=_opt_str(params, "bone_name"),
            location=_opt_vec(params, "location"),
            rotation_euler=_opt_vec(params, "rotation_euler"),
            rotation_quaternion=_opt_vec(params, "rotation_quaternion"),
            rotation_axis_angle=_opt_vec(params, "rotation_axis_angle"),
            scale=_opt_vec(params, "scale"),
            rotation_mode=_opt_str(params, "rotation_mode"),
        )
    )


def _reset_pose(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.reset_pose(
        RiggingPoseRequestVO(
            armature_name=str(params.get("armature_name", "")),
            bone_name=_opt_str(params, "bone_name"),
        )
    )


def _apply_pose_library(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.apply_pose_library(
        RiggingPoseRequestVO(
            armature_name=str(params.get("armature_name", "")),
            pose_asset_name=_opt_str(params, "pose_asset_name"),
            blend_factor=_req_float(params, "blend_factor", 1.0),
        )
    )


def _configure_bone_constraint(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.configure_bone_constraint(
        RiggingConstraintRequestVO(
            armature_name=str(params.get("armature_name", "")),
            bone_name=str(params.get("bone_name", "")),
            constraint_type=str(params.get("constraint_type", "")),
            enabled=bool(params.get("enabled", True)),
            constraint_name=_opt_str(params, "constraint_name"),
            target_object=_opt_str(params, "target_object"),
            subtarget=_opt_str(params, "subtarget"),
            influence=_req_float(params, "influence", 1.0),
            chain_count=_opt_int(params, "chain_count"),
            pole_target=_opt_str(params, "pole_target"),
            pole_subtarget=_opt_str(params, "pole_subtarget"),
        )
    )


def _configure_shape_key(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.configure_shape_key(
        RiggingShapeKeyRequestVO(
            object_name=str(params.get("object_name", "")),
            shape_key_name=str(params.get("shape_key_name", "")),
            enabled=bool(params.get("enabled", True)),
            value=_req_float(params, "value", 0.0),
            slider_min=_req_float(params, "slider_min", 0.0),
            slider_max=_req_float(params, "slider_max", 1.0),
        )
    )


def _get_deformation_state(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    return rigging.get_deformation_state(str(params.get("object_name", "")))


def _bind_armature_modifier(rigging: Any, params: dict[str, object]) -> Coroutine[Any, Any, Any]:
    enabled = bool(params.get("enabled", True))
    armature_name = _opt_str(params, "armature_name")
    if enabled and not (armature_name and armature_name.strip()):
        raise ValueError("armature_name is required when enabled is True")
    return rigging.bind_armature_modifier(
        RiggingDeformationRequestVO(
            object_name=str(params.get("object_name", "")),
            armature_name=armature_name,
            modifier_name=str(params.get("modifier_name", "Armature")),
            enabled=enabled,
            use_vertex_groups=bool(params.get("use_vertex_groups", True)),
            use_bone_envelopes=bool(params.get("use_bone_envelopes", False)),
            use_deform_preserve_volume=bool(params.get("use_deform_preserve_volume", False)),
            vertex_group=_opt_str(params, "vertex_group"),
            invert_vertex_group=bool(params.get("invert_vertex_group", False)),
        )
    )


_RIGGING_DISPATCH: dict[str, Callable[[Any, dict[str, object]], Coroutine[Any, Any, Any]]] = {
    "inspect_armature": _inspect_armature,
    "create_armature": _create_armature,
    "configure_edit_bone": _configure_edit_bone,
    "configure_bone_collection": _configure_bone_collection,
    "assign_bone_to_collection": _assign_bone_to_collection,
    "set_bone_color": _set_bone_color,
    "set_pose_bone_transform": _set_pose_bone_transform,
    "reset_pose": _reset_pose,
    "apply_pose_library": _apply_pose_library,
    "configure_bone_constraint": _configure_bone_constraint,
    "configure_shape_key": _configure_shape_key,
    "get_deformation_state": _get_deformation_state,
    "bind_armature_modifier": _bind_armature_modifier,
}


def is_rigging_action(action_name: str) -> bool:
    """Return True if action_name is handled by the rigging aggregate."""
    return action_name in _RIGGING_DISPATCH


async def dispatch_rigging_action_async(rigging: Any, action_name: str, params: dict[str, object]) -> dict[str, object]:
    """Normalize parameters and await the named rigging action through the aggregate."""
    handler = _RIGGING_DISPATCH.get(action_name)
    if handler is None:
        raise ValueError(f"unsupported rigging action: {action_name}")
    result = await handler(rigging, params)
    return asdict(result)


def dispatch_rigging_action(rigging: Any, action_name: str, params: dict[str, object]) -> dict[str, object]:
    """Normalize CLI parameters and execute the named rigging action through the aggregate."""
    if not is_rigging_action(action_name):
        raise ValueError(f"unsupported rigging action: {action_name}")
    return asyncio.run(dispatch_rigging_action_async(rigging, action_name, params))
