"""Root: MCP surface composition container.

Wires MCP surface handlers to owning feature contracts and stateless MCP utilities.
Provides a single DI entry point so surface handlers do not import feature roots directly.
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import asdict, is_dataclass
from typing import Any

from modules.asset.src.root_asset_container import create_asset_container
from modules.asset.src.taxonomy_asset_vo import (
    AssetCatalogRequestVO,
    AssetDownloadCacheVO,
    AssetExtractArchiveVO,
    AssetFilePackRequestVO,
    AssetImportBlenderVO,
    AssetLibraryLinkRequestVO,
    AssetMarkRequestVO,
)
from modules.config.src.root_config_container import ConfigContainer
from modules.dispatcher.src.root_dispatcher_container import create_dispatcher_feature
from modules.dispatcher.src.taxonomy_action_command_vo import ActionCommandVO
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.job.src.root_job_container import create_job_feature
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
from modules.security.src.root_security_container import create_security_feature
from modules.shared.src.taxonomy_core_vo import (
    AssetId,
    AssetType,
    FilePath,
    MaxSize,
    ProviderName,
    RequestId,
    ResultLimit,
    SearchQuery,
    ToolName,
)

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

    _ASSET_ACTIONS = {
        "search_assets",
        "get_provider_metadata",
        "download_asset",
        "extract_asset",
        "import_asset",
        "mark_asset",
        "clear_asset",
        "add_asset_tag",
        "remove_asset_tag",
        "generate_asset_preview",
        "create_catalog",
        "delete_catalog",
        "save_catalogs",
        "refresh_library",
        "install_bundle",
        "link_datablocks",
        "append_datablocks",
        "list_libraries",
        "pack_all",
        "unpack_all",
        "find_missing_files",
        "normalize_external_paths",
    }

    def __init__(
        self,
        schema: _McpSchemaAdapter,
        dispatcher: Any = None,
        config: Any = None,
        diagnostics: Any = None,
        asset: Any = None,
    ) -> None:
        self._schema = schema
        self._dispatcher = dispatcher
        self._config = config
        self._diagnostics = diagnostics
        self._asset = asset

    async def route_tool_call(
        self,
        tool_name: ToolName,
        payload: dict[str, Any],
        _tracking_id: RequestId | None = None,
    ) -> dict[str, Any]:
        if tool_name == "execute_command":
            action = str(payload.get("action", ""))
            args = payload.get("args", {})
            params = args if isinstance(args, dict) else {}
            if action in self._ASSET_ACTIONS and self._asset is not None:
                return await self._route_asset_action(action, params)
            if self._dispatcher is not None:
                request = ActionCommandVO(
                    action_name=action,
                    parameters=params,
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
            return asdict(res) if is_dataclass(res) else res
        if action == "extract_asset":
            res = await self._asset.extract_archive(
                AssetExtractArchiveVO(
                    artifact_path=FilePath(str(params.get("artifact_path", ""))),
                    destination=FilePath(str(params.get("destination", ""))),
                )
            )
            return asdict(res) if is_dataclass(res) else res
        if action == "import_asset":
            res = await self._asset.import_asset(
                AssetImportBlenderVO(
                    file_path=FilePath(str(params.get("file_path", ""))),
                    asset_type=AssetType(str(params.get("asset_type", "model"))),
                    asset_name=str(params.get("asset_name", "")),
                )
            )
            return asdict(res) if is_dataclass(res) else res
        req = self._build_asset_management_request(action, params)
        res = await self._asset.execute(req)
        return asdict(res) if is_dataclass(res) else res

    @staticmethod
    def _build_asset_management_request(action: str, params: dict[str, Any]) -> object:
        marking_ops = {
            "mark_asset": "mark",
            "clear_asset": "clear",
            "add_asset_tag": "tag_add",
            "remove_asset_tag": "tag_remove",
            "generate_asset_preview": "screenshot_preview",
        }
        if action in marking_ops:
            raw_tags = params.get("tags", [])
            tags = tuple(str(t) for t in raw_tags) if isinstance(raw_tags, (list, tuple)) else ()
            return AssetMarkRequestVO(
                datablock_type=str(params.get("datablock_type", "OBJECT")),
                name=str(params.get("name", "")),
                operation=marking_ops[action],
                single_user=bool(params.get("single_user", False)),
                tags=tags,
                tag=str(params["tag"]) if params.get("tag") is not None else None,
                author=str(params["author"]) if params.get("author") is not None else None,
                description=str(params["description"]) if params.get("description") is not None else None,
                license=str(params["license"]) if params.get("license") is not None else None,
                copyright=str(params["copyright"]) if params.get("copyright") is not None else None,
                preview=bool(params.get("preview", False)),
            )
        catalog_ops = {
            "create_catalog": "create",
            "delete_catalog": "delete",
            "save_catalogs": "save",
            "refresh_library": "refresh",
            "install_bundle": "install_bundle",
        }
        if action in catalog_ops:
            return AssetCatalogRequestVO(
                operation=catalog_ops[action],
                catalog_path=str(params["catalog_path"]) if params.get("catalog_path") is not None else None,
                catalog_uuid=str(params["catalog_uuid"]) if params.get("catalog_uuid") is not None else None,
                library_name=str(params["library_name"]) if params.get("library_name") is not None else None,
                bundle_path=FilePath(str(params["bundle_path"])) if params.get("bundle_path") is not None else None,
            )
        library_ops = {
            "link_datablocks": "link",
            "append_datablocks": "append",
            "list_libraries": "list_libraries",
        }
        if action in library_ops:
            raw_names = params.get("item_names", [])
            names = tuple(str(n) for n in raw_names) if isinstance(raw_names, (list, tuple)) else ()
            return AssetLibraryLinkRequestVO(
                filepath=FilePath(str(params.get("filepath", ""))),
                category=str(params.get("category", "objects")),
                item_names=names,
                operation=library_ops[action],
                link=bool(params.get("link", action == "link_datablocks")),
                limit=ResultLimit(int(params.get("limit", 100))),
            )
        packing_ops = {
            "pack_all": "pack_all",
            "unpack_all": "unpack_all",
            "find_missing_files": "find_missing_files",
            "normalize_external_paths": "normalize_paths",
        }
        return AssetFilePackRequestVO(
            operation=packing_ops[action],
            unpack_method=str(params.get("unpack_method", "USE_LOCAL")),
            target_directory=(
                FilePath(str(params["target_directory"])) if params.get("target_directory") is not None else None
            ),
            item_id=str(params["item_id"]) if params.get("item_id") is not None else None,
            path_mode=str(params.get("path_mode", "relative")),
        )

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


class McpContainer:
    """Dependency injection container for the MCP surface module."""

    def __init__(self) -> None:
        self._routing: _McpRoutingAdapter | None = None
        self._schema: _McpSchemaAdapter | None = None
        self._response: _McpResponseAdapter | None = None
        self._asset: Any = None
        self._wired: bool = False

    def wire(self) -> None:
        """Wire MCP surface to owning feature contracts."""
        if self._wired:
            return

        logger.info("Wiring MCP surface module")

        schema = _McpSchemaAdapter()
        config = ConfigContainer().build()
        security = create_security_feature()
        asset = create_asset_container(
            security_validator=security,
            security_supervisor=security,
            config_getter=config,
        ).get_orchestrator()
        dispatcher = create_dispatcher_feature(job_lifecycle=create_job_feature())

        async def redact_text(text: str) -> str:
            from modules.security.src.taxonomy_security_vo import RedactionVO

            result = await security.redact(RedactionVO(text=text))
            return "[REDACTION_FAILED]" if result.failed else result.redacted_text

        catalog_version = schema.catalog_version()
        self._schema = schema
        self._routing = _McpRoutingAdapter(schema=schema, dispatcher=dispatcher, config=config, asset=asset)
        self._response = _McpResponseAdapter(catalog_version=catalog_version, redaction_policy=redact_text)
        self._asset = asset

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
    def response(self) -> _McpResponseAdapter:
        if not self._wired or self._response is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._response


def create_mcp_feature() -> McpContainer:
    """Factory function to create and wire the MCP surface module."""
    container = McpContainer()
    container.wire()
    return container
