"""Execution adapter used by the CLI-backed dispatcher composition root."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable
from dataclasses import asdict, is_dataclass
from typing import Any

from modules.asset.src.taxonomy_asset_vo import (
    AssetDownloadCacheVO,
    AssetExtractArchiveVO,
)
from modules.cli.src.surface_cli_store import Registry
from modules.job.src.taxonomy_job_vo import (
    CancellationReason,
    CancelTaskCommand,
    CorrelationId,
    CreateTaskCommand,
    OperationType,
    TaskMetadata,
)
from modules.launcher.src.taxonomy_launcher_vo import (
    BridgeEndpointVO,
    LauncherConfigVO,
    LaunchMode,
    LaunchRequestVO,
    ProbeDepth,
)
from modules.plugin.src.taxonomy_plugin_vo import (
    PluginActionName,
    PluginCachePath,
    PluginId,
    PluginInstallPath,
    PluginMessage,
    PluginPackageRequestVO,
    PluginSha256,
    PluginSourceUrl,
)
from modules.shared.src.taxonomy_core_vo import (
    AssetId,
    AssetType,
    FilePath,
    JobId,
    MaxSize,
    ProviderName,
    SearchQuery,
)


def _get_registry() -> Registry:
    return Registry.get_instance()


class _SocketCodeExecutor:
    """Thin socket-backed code execution adapter for CLI-routed rigging actions."""

    def __init__(self, open_client: Callable[[int], Any]) -> None:
        self._open_client = open_client

    async def execute_blender_code(self, code: str) -> dict[str, object]:
        with self._open_client(_get_registry().get_port()) as client:
            response = client.send_command("execute_blender_code", {"code": code})
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "Blender code execution failed")))
        result = response.get("result", {})
        return result if isinstance(result, dict) else {"result": result}


class CliActionRouter:
    """Route local feature actions locally and Blender actions over the active TCP bridge."""

    _ASSET_ACTIONS = {
        "search_assets",
        "get_provider_metadata",
        "download_asset",
        "extract_asset",
    }
    _RIGGING_ACTIONS = {
        "inspect_armature",
        "create_armature",
        "configure_edit_bone",
        "configure_bone_collection",
        "assign_bone_to_collection",
        "set_bone_color",
        "set_pose_bone_transform",
        "reset_pose",
        "apply_pose_library",
        "configure_bone_constraint",
        "configure_shape_key",
        "get_deformation_state",
        "bind_armature_modifier",
    }
    _PLUGIN_PROVIDER_ACTIONS = {
        "create_character",
        "randomize_character",
        "remove_character",
        "install_mpfb_asset_pack",
        "inspect_mpfb_assets",
        "bind_character_to_rig",
        "create_rigify_metarig",
    }
    _PLUGIN_ACTIONS = {
        "list_plugins",
        "download_plugin",
        "verify_plugin",
        "install_plugin",
        "enable_plugin",
        "disable_plugin",
        "remove_plugin",
        "download_mpfb_asset_pack",
        "verify_mpfb_asset_pack",
    }
    _LAUNCHER_ACTIONS = {
        "launch_blender",
        "shutdown_blender",
        "get_runtime_status",
        "register_executable",
    }

    def __init__(
        self,
        launcher: object,
        *,
        job: object | None = None,
        config: object | None = None,
        security: object | None = None,
        asset: object | None = None,
        plugin: object | None = None,
        rigging: object | None = None,
        dispatcher: object | None = None,
        socket_client_factory: Callable[[int], Any] | None = None,
    ) -> None:
        self._launcher = launcher
        self._job = job
        self._config = config
        self._security = security
        self._asset = asset
        self._plugin = plugin
        self._rigging = rigging
        self._dispatcher = dispatcher
        self._socket_client_factory = socket_client_factory

    def _open_socket_client(self, port: int) -> Any:
        if self._socket_client_factory is None:
            raise RuntimeError("Socket client factory is not configured")
        return self._socket_client_factory(port)

    def execute_action(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if action_name in self._LAUNCHER_ACTIONS:
            return self._execute_launcher(action_name, params)
        if action_name in {"submit_task", "list_tasks", "get_capacity_status", "get_task_status", "cancel_task"}:
            return self._execute_job(action_name, params)
        if action_name in {"get_config", "set_config"}:
            return self._execute_config(action_name, params)
        if action_name in self._ASSET_ACTIONS:
            return self._execute_asset(action_name, params)
        if action_name in self._RIGGING_ACTIONS:
            return self._execute_rigging(action_name, params)
        if action_name in self._PLUGIN_PROVIDER_ACTIONS:
            return self._execute_plugin_provider(action_name, params)
        if action_name in self._PLUGIN_ACTIONS:
            return self._execute_plugin(action_name, params)

        if self._dispatcher is not None:
            return self._execute_dispatcher(action_name, params)

        wire_action = action_name
        with self._open_socket_client(_get_registry().get_port()) as client:
            response = client.send_command(wire_action, params)
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", f"Action failed: {action_name}")))
        result = response.get("result", {})
        return result if isinstance(result, dict) else {"result": result}

    def _execute_dispatcher(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        """Delegate a non-local action to the dispatcher aggregate for sync dispatch."""
        from modules.dispatcher.src.taxonomy_action_command_vo import ActionCommandVO

        request = ActionCommandVO(action_name=action_name, parameters=params)
        result = self._dispatcher.execute_action(request)
        if is_dataclass(result):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    def _execute_asset(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if action_name == "search_assets":
            query = SearchQuery(str(params.get("query", "curated")))
            providers = params.get("providers")
            provider_list = [str(value) for value in providers] if isinstance(providers, list) else None
            assets = asyncio.run(self._asset.search(query, provider_list))
            return {"assets": [asdict(asset) for asset in assets], "total": len(assets)}

        if action_name == "get_provider_metadata":
            provider = ProviderName(str(params.get("provider", "")).strip())
            asset_id = AssetId(str(params.get("asset_id", "")).strip())
            if not str(provider) or not str(asset_id):
                raise ValueError("provider and asset_id are required")
            return asyncio.run(self._asset.get_provider_metadata(provider, asset_id))

        if action_name == "download_asset":
            request = AssetDownloadCacheVO(
                provider=ProviderName(str(params.get("provider", "")).strip()),
                asset_id=AssetId(str(params.get("asset_id", "")).strip()),
                asset_type=AssetType(str(params.get("asset_type", "model")).strip()),
                cache_dir=FilePath(str(params.get("cache_dir", "")).strip()),
                resolution=str(params["resolution"]) if params.get("resolution") is not None else None,
                overwrite_policy=str(params.get("overwrite_policy", "reuse")),
                max_size=MaxSize(int(params["max_size"])) if params.get("max_size") is not None else None,
            )
            result = asyncio.run(self._asset.download_to_cache(request))
            return asdict(result)

        request = AssetExtractArchiveVO(
            artifact_path=FilePath(str(params.get("artifact_path", "")).strip()),
            destination=FilePath(str(params.get("destination", "")).strip()),
            max_entries=int(params.get("max_entries", 1000)),
            max_extracted_size=int(params.get("max_extracted_size", 1_073_741_824)),
            allow_symlinks=bool(params.get("allow_symlinks", False)),
        )
        result = asyncio.run(self._asset.extract_archive(request))
        return asdict(result)

    def _get_rigging(self) -> Any:
        if self._rigging is None:
            from modules.rigging.src.root_rigging_container import create_rigging_feature

            if self._socket_client_factory is None:
                raise RuntimeError("Rigging orchestrator is not configured")
            self._rigging = create_rigging_feature(code_executor=_SocketCodeExecutor(self._open_socket_client))
        return self._rigging

    def _execute_rigging(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        from modules.rigging.src.taxonomy_rigging_vo import (
            RiggingArmatureRequestVO,
            RiggingBoneCollectionRequestVO,
            RiggingConstraintRequestVO,
            RiggingDeformationRequestVO,
            RiggingPoseRequestVO,
            RiggingShapeKeyRequestVO,
        )

        rigging = self._get_rigging()
        if action_name == "inspect_armature":
            result = asyncio.run(
                rigging.inspect_armature(
                    str(params.get("object_name", "")),
                    int(params.get("limit", 100)),
                )
            )
            return asdict(result)
        if action_name == "create_armature":
            result = asyncio.run(
                rigging.create_armature(
                    RiggingArmatureRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        bone_name=str(params["bone_name"]) if params.get("bone_name") is not None else None,
                        head=params.get("head"),  # type: ignore[arg-type]
                        tail=params.get("tail"),  # type: ignore[arg-type]
                        roll=float(params["roll"]) if params.get("roll") is not None else 0.0,
                        use_deform=bool(params.get("use_deform", True)),
                    )
                )
            )
            return asdict(result)
        if action_name == "configure_edit_bone":
            result = asyncio.run(
                rigging.configure_edit_bone(
                    RiggingArmatureRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        operation=str(params.get("operation", "add")),
                        bone_name=str(params["bone_name"]) if params.get("bone_name") is not None else None,
                        new_bone_name=(
                            str(params["new_bone_name"]) if params.get("new_bone_name") is not None else None
                        ),
                        parent_name=str(params["parent_name"]) if params.get("parent_name") is not None else None,
                        head=params.get("head"),  # type: ignore[arg-type]
                        tail=params.get("tail"),  # type: ignore[arg-type]
                        roll=float(params["roll"]) if params.get("roll") is not None else 0.0,
                        use_deform=bool(params.get("use_deform", True)),
                        subdivide_cuts=int(params.get("subdivide_cuts", 1)),
                    )
                )
            )
            return asdict(result)
        if action_name == "configure_bone_collection":
            result = asyncio.run(
                rigging.configure_bone_collection(
                    RiggingBoneCollectionRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        collection_name=str(params.get("collection_name", "")),
                        operation=str(params.get("operation", "create")),
                        new_collection_name=(
                            str(params["new_collection_name"])
                            if params.get("new_collection_name") is not None
                            else None
                        ),
                        is_visible=bool(params.get("is_visible", True)),
                    )
                )
            )
            return asdict(result)
        if action_name == "assign_bone_to_collection":
            raw_bones = params.get("bone_names")
            bone_names = tuple(str(b) for b in raw_bones) if isinstance(raw_bones, (list, tuple)) else ()
            result = asyncio.run(
                rigging.assign_bone_to_collection(
                    RiggingBoneCollectionRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        collection_name=str(params.get("collection_name", "")),
                        bone_name=str(params["bone_name"]) if params.get("bone_name") is not None else None,
                        bone_names=bone_names,
                        assign=bool(params.get("assign", True)),
                    )
                )
            )
            return asdict(result)
        if action_name == "set_bone_color":
            result = asyncio.run(
                rigging.set_bone_color(
                    RiggingBoneCollectionRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        bone_name=str(params["bone_name"]) if params.get("bone_name") is not None else None,
                        palette=str(params.get("palette", "DEFAULT")),
                        custom_color=params.get("custom_color"),  # type: ignore[arg-type]
                    )
                )
            )
            return asdict(result)
        if action_name == "set_pose_bone_transform":
            result = asyncio.run(
                rigging.set_pose_bone_transform(
                    RiggingPoseRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        bone_name=str(params["bone_name"]) if params.get("bone_name") is not None else None,
                        location=params.get("location"),  # type: ignore[arg-type]
                        rotation_euler=params.get("rotation_euler"),  # type: ignore[arg-type]
                        rotation_quaternion=params.get("rotation_quaternion"),  # type: ignore[arg-type]
                        rotation_axis_angle=params.get("rotation_axis_angle"),  # type: ignore[arg-type]
                        scale=params.get("scale"),  # type: ignore[arg-type]
                        rotation_mode=(
                            str(params["rotation_mode"]) if params.get("rotation_mode") is not None else None
                        ),
                    )
                )
            )
            return asdict(result)
        if action_name == "reset_pose":
            result = asyncio.run(
                rigging.reset_pose(
                    RiggingPoseRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        bone_name=str(params["bone_name"]) if params.get("bone_name") is not None else None,
                    )
                )
            )
            return asdict(result)
        if action_name == "apply_pose_library":
            result = asyncio.run(
                rigging.apply_pose_library(
                    RiggingPoseRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        pose_asset_name=(
                            str(params["pose_asset_name"]) if params.get("pose_asset_name") is not None else None
                        ),
                        blend_factor=float(params.get("blend_factor", 1.0)),
                    )
                )
            )
            return asdict(result)
        if action_name == "configure_bone_constraint":
            result = asyncio.run(
                rigging.configure_bone_constraint(
                    RiggingConstraintRequestVO(
                        armature_name=str(params.get("armature_name", "")),
                        bone_name=str(params.get("bone_name", "")),
                        constraint_type=str(params.get("constraint_type", "")),
                        enabled=bool(params.get("enabled", True)),
                        constraint_name=(
                            str(params["constraint_name"]) if params.get("constraint_name") is not None else None
                        ),
                        target_object=str(params["target_object"]) if params.get("target_object") is not None else None,
                        subtarget=str(params["subtarget"]) if params.get("subtarget") is not None else None,
                        influence=float(params.get("influence", 1.0)),
                        chain_count=int(params["chain_count"]) if params.get("chain_count") is not None else None,
                        pole_target=str(params["pole_target"]) if params.get("pole_target") is not None else None,
                        pole_subtarget=(
                            str(params["pole_subtarget"]) if params.get("pole_subtarget") is not None else None
                        ),
                    )
                )
            )
            return asdict(result)
        if action_name == "configure_shape_key":
            result = asyncio.run(
                rigging.configure_shape_key(
                    RiggingShapeKeyRequestVO(
                        object_name=str(params.get("object_name", "")),
                        shape_key_name=str(params.get("shape_key_name", "")),
                        enabled=bool(params.get("enabled", True)),
                        value=float(params.get("value", 0.0)),
                        slider_min=float(params.get("slider_min", 0.0)),
                        slider_max=float(params.get("slider_max", 1.0)),
                    )
                )
            )
            return asdict(result)
        if action_name == "get_deformation_state":
            result = asyncio.run(rigging.get_deformation_state(str(params.get("object_name", ""))))
            return asdict(result)
        if action_name == "bind_armature_modifier":
            result = asyncio.run(
                rigging.bind_armature_modifier(
                    RiggingDeformationRequestVO(
                        object_name=str(params.get("object_name", "")),
                        armature_name=str(params["armature_name"]) if params.get("armature_name") is not None else None,
                        modifier_name=str(params.get("modifier_name", "Armature")),
                        enabled=bool(params.get("enabled", True)),
                        use_vertex_groups=bool(params.get("use_vertex_groups", True)),
                        use_bone_envelopes=bool(params.get("use_bone_envelopes", False)),
                        use_deform_preserve_volume=bool(params.get("use_deform_preserve_volume", False)),
                        vertex_group=str(params["vertex_group"]) if params.get("vertex_group") is not None else None,
                        invert_vertex_group=bool(params.get("invert_vertex_group", False)),
                    )
                )
            )
            return asdict(result)
        raise ValueError(f"unsupported rigging action: {action_name}")

    def _execute_plugin_provider(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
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
        with self._open_socket_client(_get_registry().get_port()) as client:
            response = client.send_command(command["type"], command["params"])
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "MPFB2 character operation failed")))
        result = response.get("result", {})
        return result if isinstance(result, dict) else {"result": result}

    def _execute_plugin(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if self._plugin is None:
            raise RuntimeError("Plugin container is not configured")
        if action_name == "list_plugins":
            aggregate = self._plugin.aggregate()
            return {
                "plugins": [asdict(item) for item in aggregate.health_check()],
                "capabilities": [str(item) for item in aggregate.capabilities()],
            }
        is_asset_pack = action_name in {"download_mpfb_asset_pack", "verify_mpfb_asset_pack"}
        request = PluginPackageRequestVO(
            plugin_id=PluginId(str(params.get("plugin_id", params.get("asset_pack_id", ""))).strip()),
            source_url=PluginSourceUrl(str(params.get("source_url", "")).strip()),
            sha256=PluginSha256(str(params.get("sha256", "")).strip()),
            cache_path=PluginCachePath(str(params.get("cache_path", "")).strip()),
            install_path=PluginInstallPath(str(params.get("install_path", "")).strip()),
            blender_path=PluginInstallPath(str(params.get("blender_path", "")).strip())
            if params.get("blender_path")
            else None,
            repository_id=PluginMessage(str(params.get("repository_id", "user_default")).strip()),
            extension_id=PluginId(str(params.get("extension_id", "")).strip()) if params.get("extension_id") else None,
            enable=bool(params.get("enable", True)),
            asset_pack=is_asset_pack,
        )
        result = self._plugin.package().execute(PluginActionName(action_name), request)
        return asdict(result)

    def _execute_job(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if action_name == "submit_task":
            operation_type = str(params.get("operation_type", "")).strip()
            if not operation_type:
                raise ValueError("operation_type is required")
            raw_metadata = params.get("metadata")
            metadata = None
            if raw_metadata is not None:
                if not isinstance(raw_metadata, dict):
                    raise ValueError("metadata must be an object")
                metadata = TaskMetadata({str(key): str(value) for key, value in raw_metadata.items()})
            correlation = str(params.get("correlation_id", "")).strip()
            result = self._job.submit_task(
                CreateTaskCommand(
                    operation_type=OperationType(operation_type),
                    correlation_id=CorrelationId(correlation) if correlation else None,
                    metadata=metadata,
                )
            )
            return asdict(result)

        if action_name == "list_tasks":
            snapshots = self._job.list_tasks()
            return {"tasks": [asdict(snapshot) for snapshot in snapshots], "count": len(snapshots)}

        if action_name == "get_capacity_status":
            return asdict(self._job.get_capacity_status())

        task_id = JobId(str(params.get("task_id", "")))
        if not str(task_id).strip():
            raise ValueError("task_id is required")
        if action_name == "get_task_status":
            return asdict(self._job.get_task_status(task_id))
        command = CancelTaskCommand(
            job_id=task_id,
            reason=CancellationReason(str(params.get("reason", "CLI cancellation"))),
        )
        result = self._job.cancel_task(command)
        if not result.accepted and result.outcome == "NOT_FOUND":
            raise LookupError(f"Task not found: {task_id}")
        return asdict(result)

    def _execute_config(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if action_name == "get_config":
            key = str(params.get("key", ""))
            if key:
                value = self._config.get(key)
                return {"key": key, "value": self._config.redact_dict({key: value}).get(key)}
            return {"settings": self._config.redact_dict(self._config.get_snapshot().to_dict())}

        key = str(params.get("key", ""))
        if not key:
            raise ValueError("key is required")
        raw_value = params.get("value")
        if isinstance(raw_value, str):
            try:
                value = json.loads(raw_value)
            except json.JSONDecodeError:
                value = raw_value
        else:
            value = raw_value
        snapshot = self._config.set_config(key, value)
        return {"key": key, "value": self._config.redact_dict({key: snapshot.get(key)}).get(key)}

    def _execute_launcher(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if action_name == "launch_blender":
            mode = LaunchMode(str(params.get("mode", LaunchMode.HEADLESS.value)))
            port = int(params.get("port", 9876))
            filepath = params.get("filepath")
            request = LaunchRequestVO(
                filepath=str(filepath) if filepath else None,
                mode=mode,
                bridge_endpoint=BridgeEndpointVO(port=port),
            )
            result = self._launcher.launch_and_verify(request)
        elif action_name == "shutdown_blender":
            result = self._launcher.shutdown(force=bool(params.get("force", False)))
        elif action_name == "get_runtime_status":
            result = self._launcher.check_status(depth=ProbeDepth.FULL)
        else:
            path = params.get("path")
            result = self._launcher.locate_and_register(
                LauncherConfigVO(),
                str(path) if path else None,
            )
        if is_dataclass(result):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}
