"""Execution adapter used by the CLI-backed dispatcher composition root."""

from __future__ import annotations

import asyncio
import json
import threading
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, is_dataclass
from typing import Any

from modules.asset.src.taxonomy_asset_vo import (
    AssetDownloadCacheVO,
    AssetExtractArchiveVO,
    AssetImportBlenderVO,
)
from modules.asset.src.utility_asset_shared_resolver import ASSET_ACTIONS, build_asset_management_request
from modules.cli.src.surface_cli_store import Registry
from modules.cli.src.utility_cli_geometry import GEOMETRY_ACTION_NAMES
from modules.cli.src.utility_cli_vse_dispatch import execute_vse_action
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
from modules.layout.src.utility_layout_param_builder import LAYOUT_METHOD_NAMES, LAYOUT_REQUEST_BUILDERS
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
from modules.shading.src.contract_shading_aggregate import IShadingAggregate
from modules.shading.src.taxonomy_shading_vo import (
    LightLinkingRequestVO,
    MaterialManagementRequestVO,
    MaterialSlotRequestVO,
    ShaderGraphRequestVO,
    SurfaceBsdfRequestVO,
)
from modules.shared.src.taxonomy_core_vo import (
    AssetCollectionName,
    AssetFormatHint,
    AssetId,
    AssetName,
    AssetType,
    DuplicatePolicy,
    FilePath,
    JobId,
    MaxSize,
    ProviderName,
    SearchQuery,
)
from modules.texturing.src.taxonomy_texturing_constant import TEXTURING_ACTIONS

# ─── Shared event loop for texturing dispatch ─────────────────────────────────────
# `asyncio.run` constructs a fresh event loop per call, which adds measurable latency
# under repeated CLI invocations of texturing actions. A module-level loop + lock
# amortises the cost: the loop is created once and `run_until_complete` drives each
# subsequent call.
_TEXTURING_LOOP: asyncio.AbstractEventLoop | None = None
_TEXTURING_LOOP_LOCK: threading.Lock = threading.Lock()


def _get_registry() -> Registry:
    return Registry.get_instance()


class CliActionRouter:
    """Route local feature actions locally and Blender actions over the active TCP bridge."""

    _ASSET_ACTIONS: frozenset[str] = ASSET_ACTIONS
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
    _TEXTURING_ACTIONS = TEXTURING_ACTIONS
    _SHADING_ACTIONS = {
        "duplicate_material",
        "delete_material",
        "list_materials",
        "add_material_slot",
        "assign_material_to_faces",
        "get_shader_graph",
        "add_shader_node",
        "link_shader_nodes",
        "remove_shader_node",
        "configure_principled_bsdf",
        "set_emission_shader",
        "set_light_linking",
        "get_light_linking",
    }
    _SCULPTING_ACTIONS = {
        "set_sculpt_mode",
        "symmetrize_sculpt",
        "set_pivot_position",
        "apply_brush_stroke",
        "apply_mesh_filter",
        "apply_cloth_filter",
        "configure_dyntopo",
        "flood_fill_dyntopo",
        "configure_multires",
        "subdivide_multires",
        "voxel_remesh",
        "quad_remesh",
        "init_mask",
        "filter_mask",
        "mask_from_cavity",
        "extract_masked_mesh",
        "init_face_sets",
        "create_face_set",
        "edit_face_set",
        "extract_face_set",
    }
    # AES406: geometry actions are routed through the dispatcher; their names
    # are declared in utility_cli_geometry.GEOMETRY_ACTION_NAMES.
    _GEOMETRY_ACTIONS = set(GEOMETRY_ACTION_NAMES)
    _RENDER_ACTIONS = {
        "capture_viewport",
        "get_viewport_screenshot",
        "render_scene",
        "render",
        "configure_camera",
        "configure_hdri",
        "setup_environment",
        "configure_render_settings",
        "set_render_settings",
        "configure_view_layer",
        "configure_color_management",
        "bake_objects",
        "configure_freestyle",
    }
    _VSE_ACTIONS = {
        "inspect_sequence_editor",
        "create_sequence_strip",
        "remove_sequence_strip",
        "configure_sequence_channel",
        "edit_sequence_timeline",
        "manage_sequence_meta_strip",
        "add_sequence_effect",
        "configure_sequence_modifier",
        "apply_sequence_fades",
        "configure_sequence_retiming",
        "create_sequence_text_strip",
        "configure_sequence_text_strip",
        "export_sequence_subtitles",
        "configure_sequence_proxies",
        "rebuild_sequence_proxies",
        "refresh_sequencer_cache",
        "render_sequence",
        "match_sequence_render_size",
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
        layout: object | None = None,
        texturing: object | None = None,
        shading: IShadingAggregate | None = None,
        sculpting: object | None = None,
        render: object | None = None,
        vse: object | None = None,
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
        self._layout = layout
        self._texturing = texturing
        self._shading = shading
        self._sculpting = sculpting
        self._render = render
        self._vse = vse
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
        if action_name in self._LAYOUT_ACTIONS and self._layout is not None:
            return self._execute_layout(action_name, params)
        if action_name in self._TEXTURING_ACTIONS:
            return self._execute_texturing(action_name, params)
        if action_name in self._SHADING_ACTIONS and self._shading is not None:
            return self._execute_shading(action_name, params)
        if action_name in self._SCULPTING_ACTIONS and self._sculpting is not None:
            return self._execute_sculpting(action_name, params)
        if action_name in self._GEOMETRY_ACTIONS:
            return self._execute_geometry(action_name, params)
        if self._render is not None and action_name in self._RENDER_ACTIONS:
            return self._execute_render(action_name, params)
        if self._vse is not None and action_name in self._VSE_ACTIONS:
            return self._execute_vse(action_name, params)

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

    def _execute_geometry(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        """Execute a geometry_nodes action locally via the dispatcher aggregate.

        AES406: geometry actions are declared as a closed set in
        utility_cli_geometry.GEOMETRY_ACTION_NAMES; any unknown action name is
        rejected at construction time when the class attribute is built.
        """
        if self._dispatcher is None:
            raise RuntimeError(
                "geometry_nodes actions require a dispatcher aggregate; "
                "run 'blender-arwaky init' first to create the dispatch bridge"
            )
        # Map CLI parameter keys to the wire action name expected by the dispatcher.
        # CLI convention: "node_group_name" → dispatcher key "node_group_name"
        # All parameter names pass through unchanged.
        return self._execute_dispatcher(action_name, params)

    def _execute_asset(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        if self._asset is None:
            raise RuntimeError("Asset container is not configured")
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

        if action_name == "extract_asset":
            request = AssetExtractArchiveVO(
                artifact_path=FilePath(str(params.get("artifact_path", "")).strip()),
                destination=FilePath(str(params.get("destination", "")).strip()),
                max_entries=int(params.get("max_entries", 1000)),
                max_extracted_size=int(params.get("max_extracted_size", 1_073_741_824)),
                allow_symlinks=bool(params.get("allow_symlinks", False)),
            )
            result = asyncio.run(self._asset.extract_archive(request))
            return asdict(result)

        if action_name == "import_asset":
            file_path = FilePath(str(params.get("file_path", "")).strip())
            asset_type = AssetType(str(params.get("asset_type", "model")).strip())
            target_collection = (
                AssetCollectionName(str(params["target_collection"])) if params.get("target_collection") else None
            )
            scale_normalization = bool(params.get("scale_normalization", False))
            duplicate_policy = DuplicatePolicy(str(params.get("duplicate_policy", "rename")))
            format_hint = AssetFormatHint(str(params["format_hint"])) if params.get("format_hint") else None
            request = AssetImportBlenderVO(
                file_path=file_path,
                asset_type=asset_type,
                target_collection=target_collection,
                scale_normalization=scale_normalization,
                duplicate_policy=duplicate_policy,
                format_hint=format_hint,
                asset_name=AssetName(str(params["asset_name"])) if params.get("asset_name") else None,
            )
            result = asyncio.run(self._asset.import_asset(request))
            return asdict(result)

        request = self._build_asset_management_request(action_name, params)
        result = asyncio.run(self._asset.execute(request))
        return asdict(result)

    def _get_rigging(self) -> Any:
        if self._rigging is None:
            raise RuntimeError("Rigging orchestrator is not configured")
        return self._rigging

    def _execute_rigging(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        from modules.cli.src.utility_cli_rigging import dispatch_rigging_action

        return dispatch_rigging_action(self._get_rigging(), action_name, params)

    @staticmethod
    def _parse_face_indices(params: dict[str, object]) -> tuple[int, ...]:
        raw_faces = params.get("face_indices") or []
        return tuple(int(item) for item in raw_faces) if isinstance(raw_faces, (list, tuple)) else ()

    @staticmethod
    def _parse_rgba(raw: object) -> tuple[float, float, float, float] | None:
        if isinstance(raw, (list, tuple)) and len(raw) in (3, 4):
            vals = [float(c) for c in raw]
            return (vals[0], vals[1], vals[2], vals[3] if len(vals) == 4 else 1.0)
        return None

    def _build_shading_request(self, action_name: str, params: dict[str, object]) -> Any:
        if action_name in {"duplicate_material", "delete_material", "list_materials"}:
            return MaterialManagementRequestVO(
                operation=action_name,
                material_name=str(params.get("material_name", "")),
                source_name=str(params["source_name"]) if params.get("source_name") is not None else None,
                limit=int(params.get("limit", 100)),
            )
        if action_name in {"add_material_slot", "assign_material_to_faces"}:
            return MaterialSlotRequestVO(
                operation=action_name,
                object_name=str(params.get("object_name", "")),
                material_name=str(params.get("material_name") or ""),
                slot_index=int(params["slot_index"]) if params.get("slot_index") is not None else None,
                face_indices=self._parse_face_indices(params),
            )
        if action_name in {"get_shader_graph", "add_shader_node", "link_shader_nodes", "remove_shader_node"}:
            return ShaderGraphRequestVO(
                operation=action_name,
                material_name=str(params.get("material_name", "")),
                limit=int(params.get("limit", 100)),
                node_type=str(params["node_type"]) if params.get("node_type") is not None else None,
                node_name=str(params["node_name"]) if params.get("node_name") is not None else None,
                from_node=str(params["from_node"]) if params.get("from_node") is not None else None,
                from_socket=str(params["from_socket"]) if params.get("from_socket") is not None else None,
                to_node=str(params["to_node"]) if params.get("to_node") is not None else None,
                to_socket=str(params["to_socket"]) if params.get("to_socket") is not None else None,
            )
        if action_name in {"configure_principled_bsdf", "set_emission_shader"}:
            return SurfaceBsdfRequestVO(
                operation=action_name,
                material_name=str(params.get("material_name", "")),
                base_color=self._parse_rgba(params.get("base_color")),
                metallic=float(params["metallic"]) if params.get("metallic") is not None else None,
                roughness=float(params["roughness"]) if params.get("roughness") is not None else None,
                ior=float(params["ior"]) if params.get("ior") is not None else None,
                transmission_weight=(
                    float(params["transmission_weight"]) if params.get("transmission_weight") is not None else None
                ),
                emission_color=self._parse_rgba(params.get("emission_color")),
                emission_strength=(
                    float(params["emission_strength"]) if params.get("emission_strength") is not None else None
                ),
            )
        return LightLinkingRequestVO(
            operation=action_name,
            light_name=str(params.get("light_name", "")),
            target_name=str(params["target_name"]) if params.get("target_name") is not None else None,
            role=str(params.get("role", "RECEIVER")),
            link_state=str(params.get("link_state", "INCLUDE")),
        )

    def _execute_shading(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        """Route shading domain actions through the injected IShadingAggregate."""
        if self._shading is None:
            raise RuntimeError("Shading aggregate is not configured")
        request = self._build_shading_request(action_name, params)
        result = asyncio.run(self._shading.execute(request))
        if is_dataclass(result) and not isinstance(result, type):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    def _execute_texturing(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        texturing_service: Any = self._texturing
        if texturing_service is None:
            raise RuntimeError("Texturing aggregate is not configured")
        # Reuse the module-level shared event loop so repeated CLI invocations of
        # texturing actions don't pay the cost of constructing a new loop every time.
        global _TEXTURING_LOOP
        if _TEXTURING_LOOP is None or _TEXTURING_LOOP.is_closed():
            _TEXTURING_LOOP = asyncio.new_event_loop()
        with _TEXTURING_LOOP_LOCK:
            result = _TEXTURING_LOOP.run_until_complete(texturing_service.execute(action_name, params))
        if is_dataclass(result):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    def _execute_sculpting(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        from modules.sculpting.src.taxonomy_sculpting_vo import (
            DyntopoRequestVO,
            FaceSetRequestVO,
            SculptMaskRequestVO,
            SculptModeRequestVO,
            SculptRemeshRequestVO,
            SculptStrokePointVO,
            SculptStrokeRequestVO,
        )

        object_name = str(params.get("object_name", ""))
        correlation_id = str(params.get("correlation_id") or "") or uuid.uuid4().hex

        def _as_float(val: object, default: float) -> float:
            return default if val is None else float(str(val))

        def _as_int(val: object, default: int) -> int:
            return default if val is None else int(str(val))

        if action_name in {"set_sculpt_mode", "symmetrize_sculpt", "set_pivot_position"}:
            request: object = SculptModeRequestVO(
                object_name=object_name,
                enabled=bool(params.get("enabled", True)),
                symmetry_x=bool(params.get("symmetry_x", False)),
                symmetry_y=bool(params.get("symmetry_y", False)),
                symmetry_z=bool(params.get("symmetry_z", False)),
                direction=str(params.get("direction", "POSITIVE_X")),
                pivot_mode=str(params.get("pivot_mode", "ORIGIN")),
                correlation_id=correlation_id,
            )
        elif action_name in {"apply_brush_stroke", "apply_mesh_filter", "apply_cloth_filter"}:
            raw_points = params.get("stroke_points") or []
            points: list[SculptStrokePointVO] = []
            if isinstance(raw_points, (list, tuple)):
                for item in raw_points:
                    if isinstance(item, SculptStrokePointVO):
                        points.append(item)
                    elif isinstance(item, dict):
                        loc = item.get("location", (0.0, 0.0, 0.0))
                        points.append(
                            SculptStrokePointVO(
                                location=(float(loc[0]), float(loc[1]), float(loc[2])),
                                pressure=_as_float(item.get("pressure"), 1.0),
                            )
                        )
            request = SculptStrokeRequestVO(
                object_name=object_name,
                brush_type=str(params.get("brush_type", "DRAW")),
                radius=_as_float(params.get("radius"), 50.0),
                strength=_as_float(params.get("strength"), 0.5),
                stroke_points=tuple(points),
                filter_type=str(
                    params.get("filter_type", "GRAVITY" if action_name == "apply_cloth_filter" else "SMOOTH")
                ),
                correlation_id=correlation_id,
            )
        elif action_name in {"configure_dyntopo", "flood_fill_dyntopo"}:
            request = DyntopoRequestVO(
                object_name=object_name,
                enabled=bool(params.get("enabled", True)),
                detail_size=_as_float(params.get("detail_size"), 12.0),
                refine_method=str(params.get("refine_method", "SUBDIVIDE_COLLAPSE")),
                type_method=str(params.get("type_method", "RELATIVE")),
                correlation_id=correlation_id,
            )
        elif action_name in {"configure_multires", "subdivide_multires", "voxel_remesh", "quad_remesh"}:
            request = SculptRemeshRequestVO(
                object_name=object_name,
                levels=_as_int(params.get("levels"), 1),
                sculpt_levels=_as_int(params.get("sculpt_levels"), 1),
                render_levels=_as_int(params.get("render_levels"), 1),
                voxel_size=_as_float(params.get("voxel_size"), 0.05),
                target_faces=_as_int(params.get("target_faces"), 5000),
                correlation_id=correlation_id,
            )
        elif action_name in {"init_mask", "filter_mask", "mask_from_cavity", "extract_masked_mesh"}:
            request = SculptMaskRequestVO(
                object_name=object_name,
                init_mode=str(params.get("init_mode", "RANDOM_PER_VERTEX")),
                filter_type=str(params.get("filter_type", "SMOOTH")),
                iterations=_as_int(params.get("iterations"), 1),
                threshold=_as_float(params.get("threshold"), 0.5),
                extracted_name=str(params.get("extracted_name", "")),
                correlation_id=correlation_id,
            )
        else:
            request = FaceSetRequestVO(
                object_name=object_name,
                init_mode=str(params.get("init_mode", "LOOSE_PARTS")),
                edit_mode=str(params.get("edit_mode", "GROW")),
                strength=_as_float(params.get("strength"), 0.5),
                extracted_name=str(params.get("extracted_name", "")),
                correlation_id=correlation_id,
            )

        # Keep the action → VO mapping consistent with the shared
        # SCULPT_ACTION_VO_TYPES table in the sculpting taxonomy module.
        from modules.sculpting.src.taxonomy_sculpting_code_builder_support import (
            SCULPT_ACTION_VO_TYPES,
        )

        expected_type = SCULPT_ACTION_VO_TYPES.get(action_name)
        if expected_type is not None and not isinstance(request, expected_type):
            raise ValueError(f"Action {action_name} expects {expected_type.__name__}")

        coro = getattr(self._sculpting, action_name)(request)
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            result = asyncio.run(coro)
        else:
            with ThreadPoolExecutor(max_workers=1) as pool:
                result = pool.submit(asyncio.run, coro).result()
        if is_dataclass(result) and not isinstance(result, type):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    def _build_asset_management_request(self, action_name: str, params: dict[str, object]) -> object:
        return build_asset_management_request(action_name, params)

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
        if is_dataclass(result) and not isinstance(result, type):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    def _execute_layout(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        """Route layout and consolidated scene/object actions through LayoutOrchestrator."""
        builder = LAYOUT_REQUEST_BUILDERS.get(action_name)
        if builder is None:
            raise ValueError(f"Unknown layout action: {action_name}")
        request = builder(params)
        # G-2: dispatch table shared with the MCP surface via LAYOUT_METHOD_NAMES.
        result = asyncio.run(getattr(self._layout, LAYOUT_METHOD_NAMES[action_name])(request))
        if is_dataclass(result):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    def _execute_render(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        from modules.render.src.utility_render_action_dispatch import dispatch_render_action_sync

        return dispatch_render_action_sync(self._render, action_name, params)

    def _execute_vse(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        return execute_vse_action(self._vse, action_name, params)
