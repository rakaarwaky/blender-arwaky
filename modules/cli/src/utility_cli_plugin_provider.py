"""Utility for CLI plugin provider actions.

Holds the control-flow for MPFB2/Rigify provider operations so the
surface file remains presentation-only (AES406).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


def execute_plugin_provider_action(
    open_socket_client: Callable[[int], Any],
    get_port: Callable[[], int],
    action_name: str,
    params: dict[str, object],
) -> dict[str, object]:
    """Route explicitly mapped provider operations through the Blender bridge."""
    from plugin.mpfb2.plugin_operations import (
        Mpfb2AssetPackRequest,
        Mpfb2CreateCharacterRequest,
        Mpfb2RandomizeCharacterRequest,
        Mpfb2RemoveCharacterRequest,
        map_create_character,
        map_inspect_mpfb_assets,
        map_install_mpfb_asset_pack,
        map_randomize_character,
        map_remove_character,
    )
    from plugin.rigify.plugin_operations import (
        RigifyCharacterBindingRequest,
        RigifyMetarigRequest,
        map_bind_character_to_rig,
        map_create_rigify_metarig,
    )

    rigify_actions = {
        "bind_character_to_rig",
        "create_rigify_metarig",
    }
    default_plugin_id = "rigify" if action_name in rigify_actions else "mpfb2"
    plugin_id = str(params.get("plugin_id", default_plugin_id)).strip()
    expected_plugin_id = "rigify" if action_name in rigify_actions else "mpfb2"
    if plugin_id != expected_plugin_id:
        raise ValueError(f"{action_name} is mapped only to provider {expected_plugin_id}")
    if action_name == "install_mpfb_asset_pack":
        command = map_install_mpfb_asset_pack(
            Mpfb2AssetPackRequest(
                asset_pack_id=str(params.get("asset_pack_id", "makehuman_system_assets")),
                cache_path=str(params.get("cache_path", "")),
                sha256=str(params.get("sha256", "")),
            )
        )
    elif action_name == "inspect_mpfb_assets":
        command = map_inspect_mpfb_assets()
    elif action_name == "create_character":
        command = map_create_character(Mpfb2CreateCharacterRequest(name=str(params.get("name", "MPFB_Human"))))
    elif action_name == "randomize_character":
        command = map_randomize_character(
            Mpfb2RandomizeCharacterRequest(
                name=str(params.get("name", "MPFB_RandomHuman")),
                seed=params.get("seed", 0),
            )
        )
    elif action_name == "remove_character":
        command = map_remove_character(
            Mpfb2RemoveCharacterRequest(
                object_name=str(params.get("object_name", "")),
                confirm=params.get("confirm", False),
            )
        )
    elif action_name == "bind_character_to_rig":
        command = map_bind_character_to_rig(
            RigifyCharacterBindingRequest(
                character_object_name=str(params.get("character_object_name", "")),
                armature_name=str(params.get("armature_name", "")),
                modifier_name=(str(params["modifier_name"]) if params.get("modifier_name") is not None else None),
                replace_existing=params.get("replace_existing", False),
            )
        )
    elif action_name == "create_rigify_metarig":
        command = map_create_rigify_metarig(
            RigifyMetarigRequest(
                character_object_name=str(params.get("character_object_name", "")),
                armature_name=(str(params["armature_name"]) if params.get("armature_name") else None),
                preset=str(params.get("preset", "human")),
                bind_character=params.get("bind_character", True),
                replace_existing=params.get("replace_existing", False),
            )
        )
    else:
        raise ValueError(f"unsupported provider action: {action_name}")
    with open_socket_client(get_port()) as client:
        response = client.send_command(command["type"], command["params"])
    if response.get("status") != "success":
        raise RuntimeError(str(response.get("message", "MPFB2 character operation failed")))
    result = response.get("result", {})
    return result if isinstance(result, dict) else {"result": result}
