"""Root: MCP surface composition container.

Wires MCP surface handlers to owning feature contracts and stateless MCP utilities.
Provides a single DI entry point so surface handlers do not import feature roots directly.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from dataclasses import asdict, is_dataclass
from typing import Any

from modules.asset.src.root_asset_container import create_asset_container
from modules.asset.src.taxonomy_asset_vo import (
    AssetDownloadCacheVO,
    AssetExtractArchiveVO,
    AssetImportBlenderVO,
)
from modules.asset.src.utility_asset_shared_resolver import ASSET_ACTIONS, build_asset_management_request
from modules.config.src.root_config_container import ConfigContainer
from modules.dispatcher.src.root_dispatcher_container import create_dispatcher_feature
from modules.dispatcher.src.taxonomy_action_command_vo import ActionCommandVO
from modules.dispatcher.src.taxonomy_dispatch_error import DispatchError, DispatchErrorCategory
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.dispatcher.src.taxonomy_unified_result_envelope_vo import UnifiedResultEnvelopeVO
from modules.gateway.src.capabilities_socket_client import BlenderCodeExecutorAdapter, BlenderSocketClient
from modules.gateway.src.capabilities_socket_code_executor import SocketCodeExecutor
from modules.job.src.root_job_container import create_job_feature
from modules.layout.src import LAYOUT_METHOD_NAMES, LAYOUT_REQUEST_BUILDERS, ILayoutAggregate, create_layout_feature
from modules.mcp.src.utility_response_formatter import (
    envelope_with_tracking,
    truncate_oversized,
)
from modules.mcp.src.utility_response_formatter import (
    mask_secrets as mask_response_secrets,
)
from modules.mcp.src.utility_routing_proxy import (
    build_help_result,
    validate_execute_command_input,
)
from modules.render.src.contract_render_aggregate import IRenderAggregate
from modules.render.src.root_render_container import create_render_container
from modules.render.src.utility_render_action_dispatch import (
    RENDER_ACTION_SPECS,
    dispatch_render_action_async,
)
from modules.sculpting.src.root_sculpting_container import create_sculpting_feature
from modules.security.src.root_security_container import create_security_feature
from modules.shading.src.contract_shading_aggregate import IShadingAggregate
from modules.shading.src.root_shading_container import create_shading_feature
from modules.shared.src.taxonomy_core_vo import (
    AssetCollectionName,
    AssetFormatHint,
    AssetId,
    AssetName,
    AssetType,
    DuplicatePolicy,
    FilePath,
    MaxSize,
    Prompt,
    ProviderName,
    RequestId,
    SearchQuery,
    ToolName,
)
from modules.texturing.src.root_texturing_container import create_texturing_feature
from modules.texturing.src.taxonomy_texturing_constant import TEXTURING_ACTIONS

logger = logging.getLogger("BlenderMCPServer")

_SENSITIVE_REDACT_KEYS = {
    "token",
    "secret",
    "password",
    "credential",
    "api_key",
    "authorization",
    "auth_token",
    "path",
    "file_path",
    "code",
    "prompt",
}


def _normalize_schema_parameters(parameters: dict[str, object]) -> dict[str, object]:
    properties: dict[str, dict[str, object]] = {}
    required: list[str] = []
    for name, raw_spec in parameters.items():
        spec = dict(raw_spec) if isinstance(raw_spec, dict) else {}
        declared_type = spec.get("type")
        if declared_type == "array[number]":
            spec["type"] = "array"
            spec["items"] = {"type": "number"}
        elif declared_type == "array[string]":
            spec["type"] = "array"
            spec["items"] = {"type": "string"}
        elif declared_type == "array[integer]":
            spec["type"] = "array"
            spec["items"] = {"type": "integer"}
        elif declared_type == "any":
            spec.pop("type", None)
        properties[str(name)] = spec
        if bool(spec.get("required")):
            required.append(str(name))
        spec.pop("required", None)
    return {"properties": properties, "required": required}


class _McpSchemaAdapter:
    """Thin composition adapter exposing canonical dispatcher tool schemas."""

    def __init__(self, catalog: dict[str, dict[str, dict[str, object]]] | None = None) -> None:
        self._catalog = catalog if catalog is not None else DISPATCHER_ACTION_SCHEMAS

    def catalog_version(self) -> str:
        canonical = json.dumps(self._catalog, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()[:16]

    async def get_catalog_version(self) -> str:
        return self.catalog_version()

    async def get_tool_schemas(self) -> list[dict[str, Any]]:
        version = self.catalog_version()
        schemas: list[dict[str, Any]] = []
        for owner, actions in sorted(self._catalog.items()):
            for action_name, raw_spec in sorted(actions.items()):
                parameters = raw_spec.get("parameters", {})
                normalized = _normalize_schema_parameters(parameters if isinstance(parameters, dict) else {})
                schemas.append(
                    {
                        "name": action_name,
                        "description": str(raw_spec.get("description", action_name)),
                        "inputSchema": {
                            "type": "object",
                            "properties": normalized["properties"],
                            "required": normalized["required"],
                            "additionalProperties": False,
                        },
                        "owner": owner,
                        "availability": {"status": "executable", "degraded": False},
                        "metadata": {
                            "catalog_version": version,
                            "example": f"{action_name}(...)",
                        },
                    }
                )
        return schemas


class _McpRoutingAdapter:
    """Thin composition adapter routing MCP tool calls to owning feature contracts."""

    _ASSET_ACTIONS: frozenset[str] = ASSET_ACTIONS

    def __init__(
        self,
        schema: _McpSchemaAdapter,
        dispatcher: Any = None,
        config: Any = None,
        diagnostics: Any = None,
        asset: Any = None,
        rigging: Any = None,
        layout: ILayoutAggregate | None = None,
        texturing: Any = None,
        sculpting: Any = None,
        _render: IRenderAggregate | None = None,
    ) -> None:
        self._schema = schema
        self._dispatcher = dispatcher
        self._config = config
        self._diagnostics = diagnostics
        self._asset = asset
        self._rigging = rigging
        self._layout = layout
        self._texturing = texturing
        self._sculpting = sculpting
        self._render = _render

    async def route_tool_call(
        self,
        tool_name: ToolName,
        payload: dict[str, Any],
        _tracking_id: RequestId | None = None,
    ) -> dict[str, Any] | Any:
        if tool_name == "execute_command":
            action = str(payload.get("action", ""))
            args = payload.get("args", {})
            params = args if isinstance(args, dict) else {}
            if action in self._ASSET_ACTIONS and self._asset is not None:
                return await self._route_asset_action(action, params)
            if str(action) in TEXTURING_ACTIONS and self._texturing is not None:
                return await self._texturing.execute(str(action), params)
            if self._rigging is not None:
                from modules.cli.src.utility_cli_rigging import dispatch_rigging_action_async, is_rigging_action

                if is_rigging_action(action):
                    return await dispatch_rigging_action_async(self._rigging, action, params)
            if self._render is not None and action in RENDER_ACTION_SPECS:
                return await dispatch_render_action_async(self._render, action, params)
            if self._dispatcher is not None:
                request = ActionCommandVO(
                    action_name=action,
                    parameters=params,
                )
                if self._layout is not None and action in LAYOUT_REQUEST_BUILDERS:
                    try:
                        validated = self._dispatcher.validate_request(request)
                        result = await self._route_layout_action(action, params)
                        return UnifiedResultEnvelopeVO.success_envelope(
                            message=f"Action {action} dispatched successfully",
                            tracking_id=validated.validated_tracking_id or "",
                            data=result,
                            metadata={"action_name": action, "owning_feature_ref": "layout"},
                        )
                    except DispatchError as exc:
                        return UnifiedResultEnvelopeVO.error_envelope(
                            message=str(exc),
                            tracking_id=request.validated_tracking_id,
                            error_category=exc.error_category,
                        )
                    except ValueError as exc:
                        return UnifiedResultEnvelopeVO.error_envelope(
                            message=str(exc),
                            tracking_id=request.validated_tracking_id,
                            error_category=DispatchErrorCategory.VALIDATION,
                        )
                    except Exception as exc:
                        return UnifiedResultEnvelopeVO.error_envelope(
                            message=str(exc),
                            tracking_id=request.validated_tracking_id,
                            error_category=DispatchErrorCategory.EXECUTION,
                        )
                return self._dispatcher.execute_action(request)
            raise RuntimeError("Dispatcher aggregate not configured — check container wiring")

        if tool_name == "list_commands":
            return {
                "actions": await self._schema.get_tool_schemas(),
                "catalog_version": await self._schema.get_catalog_version(),
            }

        if tool_name == "health_check":
            if self._diagnostics is not None:
                return self._diagnostics.get_snapshot()
            return {"health": "ok"}

        if tool_name == "get_config":
            if self._config is not None and hasattr(self._config, "get_snapshot"):
                return self._config.get_snapshot()
            return {}

        if tool_name == "help":
            return build_help_result(payload.get("topic"))

        raise ValueError(f"Unknown tool: '{tool_name}' — check tool catalog registration")

    async def _route_layout_action(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        if self._layout is None:
            raise RuntimeError("Layout aggregate not configured")
        builder = LAYOUT_REQUEST_BUILDERS[action]
        request = builder(params)
        # G-2: dispatch table shared with the CLI surface via LAYOUT_METHOD_NAMES.
        result = await getattr(self._layout, LAYOUT_METHOD_NAMES[action])(request)
        if is_dataclass(result):
            return asdict(result)
        return result if isinstance(result, dict) else {"result": result}

    async def _route_asset_action(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        if action == "search_assets":
            query = SearchQuery(str(params.get("query", "curated")))
            providers = params.get("providers")
            provider_list = [str(v) for v in providers] if isinstance(providers, list) else None
            assets = await self._asset.search(query, provider_list)
            return {"assets": [asdict(a) if is_dataclass(a) else a for a in assets], "total": len(assets)}
        if action == "get_provider_metadata":
            return await self._asset.get_provider_metadata(
                ProviderName(str(params.get("provider", ""))),
                AssetId(str(params.get("asset_id", ""))),
            )
        if action == "download_asset":
            res = await self._asset.download_to_cache(
                AssetDownloadCacheVO(
                    provider=ProviderName(str(params.get("provider", ""))),
                    asset_id=AssetId(str(params.get("asset_id", ""))),
                    asset_type=AssetType(str(params.get("asset_type", "model"))),
                    cache_dir=FilePath(str(params.get("cache_dir", ""))),
                    resolution=str(params["resolution"]) if params.get("resolution") is not None else None,
                    overwrite_policy=str(params.get("overwrite_policy", "reuse")),
                    max_size=MaxSize(int(params["max_size"])) if params.get("max_size") is not None else None,
                )
            )
            return asdict(res) if is_dataclass(res) and not isinstance(res, type) else res
        if action == "extract_asset":
            res = await self._asset.extract_archive(
                AssetExtractArchiveVO(
                    artifact_path=FilePath(str(params.get("artifact_path", ""))),
                    destination=FilePath(str(params.get("destination", ""))),
                    max_entries=int(params.get("max_entries", 1000)),
                    max_extracted_size=int(params.get("max_extracted_size", 1_073_741_824)),
                    allow_symlinks=bool(params.get("allow_symlinks", False)),
                )
            )
            return asdict(res) if is_dataclass(res) and not isinstance(res, type) else res
        if action == "import_asset":
            res = await self._asset.import_asset(
                AssetImportBlenderVO(
                    file_path=FilePath(str(params.get("file_path", ""))),
                    asset_type=AssetType(str(params.get("asset_type", "model"))),
                    target_collection=AssetCollectionName(str(params["target_collection"]))
                    if params.get("target_collection")
                    else None,
                    scale_normalization=bool(params.get("scale_normalization", False)),
                    duplicate_policy=DuplicatePolicy(str(params.get("duplicate_policy", "rename"))),
                    format_hint=AssetFormatHint(str(params["format_hint"])) if params.get("format_hint") else None,
                    asset_name=AssetName(str(params["asset_name"])) if params.get("asset_name") else None,
                ),
            )
            return asdict(res) if is_dataclass(res) and not isinstance(res, type) else res
        req = self._build_asset_management_request(action, params)
        res = await self._asset.execute(req)
        return asdict(res) if is_dataclass(res) and not isinstance(res, type) else res

    @staticmethod
    def _build_asset_management_request(action: str, params: dict[str, Any]) -> object:
        return build_asset_management_request(action, params)

    async def validate_tool_input(
        self,
        tool_name: str,
        payload: dict[str, Any],
        _strict_mode: bool = True,
    ) -> list[str]:
        if not isinstance(payload, dict):
            return ["payload must be a dictionary"]
        if tool_name == "execute_command":
            return validate_execute_command_input(payload)
        if tool_name == "get_config":
            key = payload.get("key")
            if key is not None and not isinstance(key, str):
                return ["key must be a string or omitted"]
        if tool_name == "help":
            topic = payload.get("topic")
            if topic is not None and not isinstance(topic, str):
                return ["topic must be a string or omitted"]
        return []


class _McpResponseAdapter:
    """Thin composition adapter formatting MCP responses via pure utilities."""

    MAX_RESPONSE_SIZE: int = 1_000_000

    def __init__(
        self,
        max_size: int = MAX_RESPONSE_SIZE,
        catalog_version: str = "unknown",
        redaction_policy: Any = None,
    ) -> None:
        self._max_size = max_size
        self._catalog_version = catalog_version
        self._redaction_policy = redaction_policy

    async def format_response(
        self,
        result: Any,
        tool_name: ToolName,
        tracking_id: RequestId | None = None,
        error_category: str | None = None,
    ) -> dict[str, Any]:
        upstream_tracking_id = result.get("tracking_id") if isinstance(result, dict) else None
        tid = tracking_id or upstream_tracking_id or None

        envelope = envelope_with_tracking(
            result=result,
            tool_name=str(tool_name),
            tracking_id=str(tid) if tid else None,
            error_category=error_category,
            catalog_version=self._catalog_version,
        )

        if len(str(envelope).encode("utf-8")) > self._max_size:
            envelope = truncate_oversized(envelope, self._max_size)
            envelope["metadata"]["catalog_version"] = self._catalog_version

        return await self.mask_secrets(envelope)

    async def mask_secrets(self, response: dict[str, Any]) -> dict[str, Any]:
        async def redact(value: Any, key: str | None = None) -> Any:
            if key and any(pattern in key.lower() for pattern in _SENSITIVE_REDACT_KEYS):
                return "[REDACTED]"
            if isinstance(value, dict):
                return {str(k): await redact(v, str(k)) for k, v in value.items()}
            if isinstance(value, (list, tuple)):
                return [await redact(item) for item in value]
            if isinstance(value, str) and self._redaction_policy is not None:
                return await self._redaction_policy(value)
            return value

        redacted = await redact(response)
        if isinstance(redacted, dict):
            return mask_response_secrets(redacted)
        return {"data": redacted}


class _McpSocketCodeExecutor:
    """Lazy socket-backed code executor for MCP surface feature containers."""

    async def execute_blender_code(self, code: str) -> dict[str, Any]:
        from modules.cli.src.surface_cli_store import Registry
        from modules.gateway.src.capabilities_socket_client import BlenderSocketClient

        with BlenderSocketClient(port=Registry.get_instance().get_port()) as client:
            response = client.send_command("execute_blender_code", {"code": code})
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "Blender code execution failed")))
        result = response.get("result", {})
        if not isinstance(result, dict):
            result = {"result": result}
        return result

    async def execute_python(self, code: object) -> Prompt:
        """Gateway ICodeExecutionProtocol-style async alias used by render/texturing
        feature containers that type the executor as IPythonCodeExecutorProtocol."""
        import json as _json

        payload = await self.execute_blender_code(str(code))
        if isinstance(payload, dict) and "output" in payload:
            return Prompt(str(payload["output"]))
        return Prompt(_json.dumps(payload))


def _resolve_mcp_blender_port() -> int:
    return int(os.environ.get("BLENDER_PORT", "9876"))


class McpContainer:
    """Dependency injection container for the MCP surface module."""

    def __init__(self) -> None:
        self._routing: _McpRoutingAdapter | None = None
        self._schema: _McpSchemaAdapter | None = None
        self._response: _McpResponseAdapter | None = None
        self._asset: Any = None
        self._rigging: Any = None
        self._layout: ILayoutAggregate | None = None
        self._texturing: Any = None
        self._sculpting: Any = None
        self._shading: IShadingAggregate | None = None
        self._render: IRenderAggregate | None = None
        self._wired: bool = False

    def wire(self, *, code_executor: Any = None) -> None:
        """Wire MCP surface to owning feature contracts.

        ``code_executor`` (optional) overrides the default socket-backed executor
        for the texturing/sculpting/rigging feature containers — tests inject a
        stub.
        """
        if self._wired:
            return

        logger.info("Wiring MCP surface module")

        executor = code_executor if code_executor is not None else _McpSocketCodeExecutor()
        schema = _McpSchemaAdapter()
        config = ConfigContainer().build()
        security = create_security_feature()
        gateway_client = BlenderSocketClient()
        asset = create_asset_container(
            security_validator=security,
            security_supervisor=security,
            config_getter=config,
            gateway_client=gateway_client,
        ).get_orchestrator()

        render = create_render_container(
            code_executor=SocketCodeExecutor(),
            security_validator=security,
        ).get_orchestrator()
        dispatcher = create_dispatcher_feature(job_lifecycle=create_job_feature())
        from modules.rigging.src.root_rigging_container import create_rigging_feature

        rigging = create_rigging_feature(code_executor=executor)

        async def redact_text(text: str) -> str:
            from modules.security.src.taxonomy_security_vo import RedactionVO

            result = await security.redact(RedactionVO(text=text))
            return "[REDACTION_FAILED]" if result.failed else result.redacted_text

        catalog_version = schema.catalog_version()
        layout = create_layout_feature(code_executor=SocketCodeExecutor())
        texturing = create_texturing_feature(
            code_executor=executor,
            security_validator=security,
        )
        sculpting = create_sculpting_feature(code_executor=executor)
        shading = create_shading_feature(BlenderCodeExecutorAdapter(_resolve_mcp_blender_port))
        self._schema = schema
        self._routing = _McpRoutingAdapter(
            schema=schema,
            dispatcher=dispatcher,
            config=config,
            asset=asset,
            rigging=rigging,
            layout=layout,
            texturing=texturing,
            sculpting=sculpting,
            _render=render,
        )
        self._response = _McpResponseAdapter(catalog_version=catalog_version, redaction_policy=redact_text)
        self._asset = asset
        self._rigging = rigging
        self._layout = layout
        self._texturing = texturing
        self._sculpting = sculpting
        self._shading = shading
        self._render = render

        self._wired = True
        logger.info("MCP surface module wired successfully")

    @property
    def routing(self) -> _McpRoutingAdapter:
        if not self._wired or self._routing is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._routing

    @property
    def schema(self) -> _McpSchemaAdapter:
        if not self._wired or self._schema is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._schema

    @property
    def asset(self) -> Any:
        if not self._wired or self._asset is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._asset

    @property
    def rigging(self) -> Any:
        if not self._wired or self._rigging is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._rigging

    @property
    def layout(self) -> ILayoutAggregate:
        if not self._wired or self._layout is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._layout

    @property
    def texturing(self) -> Any:
        """Public texturing aggregate used by the MCP surface and by direct callers.

        Kept public (not a private `_texturing` alias) because `unit_texturing_feature.py`
        and the MCP tool surface access `.execute(...)` on it — a private name would be a
        footgun for the documented `mcp.texturing.execute(action, args)` path.
        """
        if not self._wired or self._texturing is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._texturing

    @property
    def sculpting(self) -> Any:
        if not self._wired or self._sculpting is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._sculpting

    @property
    def shading(self) -> IShadingAggregate:
        if not self._wired or self._shading is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._shading

    @property
    def render(self) -> IRenderAggregate:
        if not self._wired or self._render is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._render

    @property
    def response(self) -> _McpResponseAdapter:
        if not self._wired or self._response is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._response


def create_mcp_feature() -> McpContainer:
    """Factory function to create and wire the MCP surface module."""
    container = McpContainer()
    container.wire()
    return container
