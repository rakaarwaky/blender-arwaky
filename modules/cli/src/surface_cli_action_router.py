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
from modules.layout.src.taxonomy_layout_vo import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    ObjectDeletionRequestVO,
    SceneCleanupRequestVO,
    SceneInspectionRequestVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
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


class CliActionRouter:
    """Route local feature actions locally and Blender actions over the active TCP bridge."""

    _ASSET_ACTIONS = {
        "search_assets",
        "get_provider_metadata",
        "download_asset",
        "extract_asset",
    }
    _PLUGIN_PROVIDER_ACTIONS = {
        "create_character",
        "randomize_character",
        "remove_character",
        "install_mpfb_asset_pack",
        "inspect_mpfb_assets",
        "inspect_armature",
        "set_pose_bone_transform",
        "configure_bone_constraint",
        "get_deformation_state",
        "configure_shape_key",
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
    _LAYOUT_ACTIONS = {
        "get_scene_info",
        "get_object_info",
        "create_collection",
        "link_to_collection",
        "set_parent",
        "set_collection_visibility",
        "place_asset",
        "delete_object",
        "cleanup_scene",
        "set_workspace",
        "set_area_space",
        "split_area",
        "set_viewport_shading",
        "frame_viewport",
        "set_viewport_view",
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
        layout: object | None = None,
        dispatcher: object | None = None,
        socket_client_factory: Callable[[int], Any] | None = None,
    ) -> None:
        self._launcher = launcher
        self._job = job
        self._config = config
        self._security = security
        self._asset = asset
        self._plugin = plugin
        self._layout = layout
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
        if action_name in self._PLUGIN_PROVIDER_ACTIONS:
            return self._execute_plugin_provider(action_name, params)
        if action_name in self._PLUGIN_ACTIONS:
            return self._execute_plugin(action_name, params)
        if action_name in self._LAYOUT_ACTIONS and self._layout is not None:
            return self._execute_layout(action_name, params)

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
            RigifyBoneConstraintRequest,
            RigifyCharacterBindingRequest,
            RigifyDeformationStateRequest,
            RigifyInspectArmatureRequest,
            RigifyMetarigRequest,
            RigifyPoseBoneTransformRequest,
            RigifyShapeKeyRequest,
            map_bind_character_to_rig,
            map_configure_bone_constraint,
            map_configure_shape_key,
            map_create_rigify_metarig,
            map_get_deformation_state,
            map_inspect_armature,
            map_set_pose_bone_transform,
        )

        rigify_actions = {
            "inspect_armature",
            "set_pose_bone_transform",
            "configure_bone_constraint",
            "get_deformation_state",
            "configure_shape_key",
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
        elif action_name == "inspect_armature":
            command = map_inspect_armature(
                RigifyInspectArmatureRequest(
                    object_name=str(params.get("object_name", "")),
                    limit=int(params.get("limit", 100)),
                )
            )
        elif action_name == "set_pose_bone_transform":
            command = map_set_pose_bone_transform(
                RigifyPoseBoneTransformRequest(
                    armature_name=str(params.get("armature_name", "")),
                    bone_name=str(params.get("bone_name", "")),
                    location=params.get("location"),
                    rotation_euler=params.get("rotation_euler"),
                    scale=params.get("scale"),
                )
            )
        elif action_name == "configure_bone_constraint":
            command = map_configure_bone_constraint(
                RigifyBoneConstraintRequest(
                    armature_name=str(params.get("armature_name", "")),
                    bone_name=str(params.get("bone_name", "")),
                    constraint_type=str(params.get("constraint_type", "")),
                    enabled=params.get("enabled", False),
                    constraint_name=(
                        str(params["constraint_name"]) if params.get("constraint_name") is not None else None
                    ),
                    target_object=str(params["target_object"]) if params.get("target_object") is not None else None,
                    subtarget=str(params["subtarget"]) if params.get("subtarget") is not None else None,
                )
            )
        elif action_name == "get_deformation_state":
            command = map_get_deformation_state(
                RigifyDeformationStateRequest(object_name=str(params.get("object_name", "")))
            )
        elif action_name == "configure_shape_key":
            command = map_configure_shape_key(
                RigifyShapeKeyRequest(
                    object_name=str(params.get("object_name", "")),
                    shape_key_name=str(params.get("shape_key_name", "")),
                    enabled=params.get("enabled", False),
                    value=params.get("value", 0.0),
                    slider_min=params.get("slider_min", 0.0),
                    slider_max=params.get("slider_max", 1.0),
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

    def _execute_layout(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        """Route layout and consolidated scene/object actions through LayoutOrchestrator."""
        request: object
        if action_name == "get_scene_info":
            kwargs: dict[str, Any] = {
                "filter_type": str(params["filter_type"]) if params.get("filter_type") is not None else None,
                "include_hidden": bool(params.get("include_hidden", False)),
                "detail_level": str(params.get("detail_level", "standard")),
            }
            if params.get("limit") is not None:
                kwargs["limit"] = int(str(params["limit"]))
            request = SceneInspectionRequestVO(**kwargs)
            result = asyncio.run(self._layout.get_scene_info(request))
        elif action_name == "get_object_info":
            object_name = str(params.get("object_name", params.get("name", ""))).strip()
            if not object_name:
                raise ValueError("get_object_info requires --object-name")
            request = SceneInspectionRequestVO(object_name=object_name)
            result = asyncio.run(self._layout.get_object_info(request))
        elif action_name == "create_collection":
            collection_name = str(params.get("collection_name", "")).strip()
            if not collection_name:
                raise ValueError("create_collection requires --collection-name")
            request = CollectionHierarchyRequestVO(
                collection_name=collection_name,
                parent_collection=str(params["parent_collection"]) if params.get("parent_collection") else None,
            )
            result = asyncio.run(self._layout.create_collection(request))
        elif action_name == "link_to_collection":
            collection_name = str(params.get("collection_name", "")).strip()
            if not collection_name:
                raise ValueError("link_to_collection requires --collection-name")
            raw_names = params.get("object_names", ())
            names = tuple(str(n) for n in raw_names) if isinstance(raw_names, (list, tuple)) else ()
            request = CollectionHierarchyRequestVO(
                collection_name=collection_name,
                object_names=names,
                object_name=str(params["object_name"]) if params.get("object_name") else None,
                unlink=bool(params.get("unlink", False)),
            )
            result = asyncio.run(self._layout.link_to_collection(request))
        elif action_name == "set_parent":
            object_name = str(params.get("object_name", "")).strip()
            if not object_name:
                raise ValueError("set_parent requires --object-name")
            request = CollectionHierarchyRequestVO(
                object_name=object_name,
                parent_object_name=str(params["parent_object_name"]) if params.get("parent_object_name") else None,
            )
            result = asyncio.run(self._layout.set_parent(request))
        elif action_name == "set_collection_visibility":
            collection_name = str(params.get("collection_name", "")).strip()
            if not collection_name:
                raise ValueError("set_collection_visibility requires --collection-name")
            request = CollectionHierarchyRequestVO(
                collection_name=collection_name,
                hide_viewport=bool(params["hide_viewport"]) if params.get("hide_viewport") is not None else None,
                hide_render=bool(params["hide_render"]) if params.get("hide_render") is not None else None,
            )
            result = asyncio.run(self._layout.set_collection_visibility(request))
        elif action_name == "place_asset":
            asset_ref = str(params.get("asset_ref", params.get("asset_id", params.get("name", "")))).strip()
            if not asset_ref:
                raise ValueError("place_asset requires --asset-ref")
            raw_loc = params.get("location", (0.0, 0.0, 0.0))
            raw_rot = params.get("rotation", (0.0, 0.0, 0.0))
            raw_scl = params.get("scale", (1.0, 1.0, 1.0))
            loc = tuple(float(v) for v in raw_loc) if isinstance(raw_loc, (list, tuple)) else (0.0, 0.0, 0.0)
            rot = tuple(float(v) for v in raw_rot) if isinstance(raw_rot, (list, tuple)) else (0.0, 0.0, 0.0)
            scl = tuple(float(v) for v in raw_scl) if isinstance(raw_scl, (list, tuple)) else (1.0, 1.0, 1.0)
            request = AssetPlacementRequestVO(
                asset_ref=asset_ref,
                instance_name=str(params["instance_name"]) if params.get("instance_name") else None,
                collection_name=str(params["collection_name"]) if params.get("collection_name") else None,
                location=(loc[0], loc[1], loc[2]),
                rotation=(rot[0], rot[1], rot[2]),
                scale=(scl[0], scl[1], scl[2]),
                linked=bool(params.get("linked", False)),
            )
            result = asyncio.run(self._layout.place_asset(request))
        elif action_name == "delete_object":
            object_name = str(params.get("object_name", params.get("name", ""))).strip()
            if not object_name:
                raise ValueError("delete_object requires --object-name")
            request = ObjectDeletionRequestVO(
                object_name=object_name,
                purge_data=bool(params.get("purge_data", False)),
                force=bool(params.get("force", False)),
            )
            result = asyncio.run(self._layout.delete_object(request))
        elif action_name == "cleanup_scene":
            raw_prot = params.get("protected_names", ())
            prot = tuple(str(p) for p in raw_prot) if isinstance(raw_prot, (list, tuple)) else ()
            mode_to_scope = {"all": "ALL_UNPROTECTED", "objects": "EMPTY_COLLECTIONS", "meshes": "ORPHANS"}
            raw_scope = params.get("scope")
            if raw_scope is None and params.get("mode") is not None:
                raw_scope = mode_to_scope.get(str(params["mode"]), str(params["mode"]))
            cleanup_kwargs: dict[str, Any] = {
                "protected_names": prot,
                "dry_run": bool(params.get("dry_run", True)),
                "force": bool(params.get("force", False)),
            }
            if raw_scope is not None:
                cleanup_kwargs["scope"] = str(raw_scope)
            request = SceneCleanupRequestVO(**cleanup_kwargs)
            result = asyncio.run(self._layout.cleanup_scene(request))
        elif action_name == "set_workspace":
            workspace_name = str(params.get("workspace_name", "")).strip()
            if not workspace_name:
                raise ValueError("set_workspace requires --workspace-name")
            request = WorkspaceLayoutRequestVO(workspace_name=workspace_name)
            result = asyncio.run(self._layout.set_workspace(request))
        elif action_name == "set_area_space":
            space_type = str(params.get("space_type", "")).strip()
            if not space_type:
                raise ValueError("set_area_space requires --space-type")
            area_kwargs: dict[str, Any] = {"space_type": space_type}
            if params.get("area_index") is not None:
                area_kwargs["area_index"] = int(str(params["area_index"]))
            request = WorkspaceLayoutRequestVO(**area_kwargs)
            result = asyncio.run(self._layout.set_area_space(request))
        elif action_name == "split_area":
            split_kwargs: dict[str, Any] = {}
            if params.get("area_index") is not None:
                split_kwargs["area_index"] = int(str(params["area_index"]))
            if params.get("split_direction") is not None:
                split_kwargs["split_direction"] = str(params["split_direction"])
            if params.get("split_factor") is not None:
                split_kwargs["split_factor"] = float(str(params["split_factor"]))
            request = WorkspaceLayoutRequestVO(**split_kwargs)
            result = asyncio.run(self._layout.split_area(request))
        elif action_name == "set_viewport_shading":
            shading_mode = str(params.get("shading_mode", "")).strip()
            if not shading_mode:
                raise ValueError("set_viewport_shading requires --shading-mode")
            request = ViewportNavigationRequestVO(shading_mode=shading_mode)
            result = asyncio.run(self._layout.set_viewport_shading(request))
        elif action_name == "frame_viewport":
            request = ViewportNavigationRequestVO(
                frame_target=str(params["frame_target"]) if params.get("frame_target") else None,
                view_all=bool(params.get("view_all", False)),
            )
            result = asyncio.run(self._layout.frame_viewport(request))
        else:
            raw_loc = params.get("view_location")
            view_loc = tuple(float(v) for v in raw_loc) if isinstance(raw_loc, (list, tuple)) else None
            request = ViewportNavigationRequestVO(
                view_perspective=str(params["view_perspective"]) if params.get("view_perspective") else None,
                view_location=(view_loc[0], view_loc[1], view_loc[2]) if view_loc and len(view_loc) == 3 else None,
                view_distance=float(params["view_distance"]) if params.get("view_distance") is not None else None,
            )
            result = asyncio.run(self._layout.set_viewport_view(request))

        if is_dataclass(result):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}
