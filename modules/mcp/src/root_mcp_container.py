"""Root: MCP surface composition container.

Wires MCP surface handlers to owning feature contracts and stateless MCP utilities.
Provides a single DI entry point so surface handlers do not import feature roots directly.
"""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

from modules.asset.src.root_asset_container import create_asset_container
from modules.config.src.root_config_container import ConfigContainer
from modules.dispatcher.src.root_dispatcher_container import create_dispatcher_feature
from modules.dispatcher.src.taxonomy_action_command_vo import ActionCommandVO
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.gateway.src.capabilities_socket_client import BlenderCodeExecutorAdapter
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
from modules.shading.src.contract_shading_aggregate import IShadingAggregate
from modules.shading.src.root_shading_container import create_shading_feature
from modules.shared.src.taxonomy_core_vo import RequestId, ToolName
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


class _McpBridgeCodeExecutor:
    """MCP-local code-execution bridge over the active Blender socket.

    The port is resolved from the CLI `Registry` singleton so that the MCP
    surface picks up the port configured by `blender-arwaky` without a
    separate wiring step. This mirrors the CLI's `_CliBridgeCodeExecutor`.
    """

    async def execute_blender_code(self, code: str) -> dict[str, object]:
        from modules.cli.src.surface_cli_store import Registry
        from modules.gateway.src.capabilities_socket_client import BlenderSocketClient

        port = Registry.get_instance().get_port()
        with BlenderSocketClient(port=port) as client:
            response = client.send_command("execute_blender_code", {"code": code})
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "Blender execution failed")))
        payload = response.get("result", {})
        return payload if isinstance(payload, dict) else {"result": payload}


class _McpRoutingAdapter:
    """Thin composition adapter routing MCP tool calls to owning feature contracts."""

    def __init__(
        self,
        schema: _McpSchemaAdapter,
        dispatcher: Any = None,
        config: Any = None,
        diagnostics: Any = None,
        texturing: Any = None,
    ) -> None:
        self._schema = schema
        self._dispatcher = dispatcher
        self._config = config
        self._diagnostics = diagnostics
        self._texturing = texturing

    async def route_tool_call(
        self,
        tool_name: ToolName,
        payload: dict[str, Any],
        _tracking_id: RequestId | None = None,
    ) -> dict[str, Any]:
        if tool_name == "execute_command":
            action = payload.get("action", "")
            args = payload.get("args", {})
            if str(action) in TEXTURING_ACTIONS and self._texturing is not None:
                return await self._texturing.execute(str(action), args if isinstance(args, dict) else {})
            if self._dispatcher is not None:
                request = ActionCommandVO(
                    action_name=str(action),
                    parameters=args if isinstance(args, dict) else {},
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


def _resolve_mcp_blender_port() -> int:
    import os

    return int(os.environ.get("BLENDER_PORT", "9876"))


class McpContainer:
    """Dependency injection container for the MCP surface module."""

    def __init__(self) -> None:
        self._routing: _McpRoutingAdapter | None = None
        self._schema: _McpSchemaAdapter | None = None
        self._response: _McpResponseAdapter | None = None
        self._asset: Any = None
        self._texturing: Any = None
        self._shading: IShadingAggregate | None = None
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
        texturing = create_texturing_feature(
            code_executor=_McpBridgeCodeExecutor(),
            security_validator=security,
        )
        # `_texturing` is intentionally exposed as a public property so that
        # `McpContainer` consumers (e.g., the MCP tool surface) can call
        # `texturing.execute(action, args)` directly without going through
        # `routing.route_tool_call`. It is exercised by `unit_texturing_feature.py`.
        dispatcher = create_dispatcher_feature(job_lifecycle=create_job_feature())
        shading = create_shading_feature(BlenderCodeExecutorAdapter(_resolve_mcp_blender_port))

        async def redact_text(text: str) -> str:
            from modules.security.src.taxonomy_security_vo import RedactionVO

            result = await security.redact(RedactionVO(text=text))
            return "[REDACTION_FAILED]" if result.failed else result.redacted_text

        catalog_version = schema.catalog_version()
        self._schema = schema
        self._routing = _McpRoutingAdapter(
            schema=schema,
            dispatcher=dispatcher,
            config=config,
            texturing=texturing,
        )
        self._response = _McpResponseAdapter(catalog_version=catalog_version, redaction_policy=redact_text)
        self._asset = asset
        self._texturing = texturing
        self._shading = shading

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
    def shading(self) -> IShadingAggregate:
        if not self._wired or self._shading is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._shading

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
