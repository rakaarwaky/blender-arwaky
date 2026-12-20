"""MCP routing proxy — implements IMcpRoutingProtocol.

Routes tool calls to owning feature aggregates via contract protocols.
FR-MCP-002: Direct mapping — no retries, no reordering, no composition.
"""

from __future__ import annotations

import logging
from typing import Any

from modules.cli.src.contract_cli_protocol import IActionRouterProtocol
from modules.dispatcher.src.taxonomy_action_command_vo import ActionCommandVO
from modules.mcp.src.contract_mcp_protocol import IMcpRoutingProtocol, IMcpSchemaProtocol
from modules.shared.src.taxonomy_core_vo import RequestId, ToolName

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class McpRoutingImpl(IMcpRoutingProtocol):
    """MCP routing implementation that delegates to owning feature contracts."""

    def __init__(
        self,
        dispatcher: Any | None = None,
        diagnostics: Any | None = None,
        config: Any | None = None,
        schema: IMcpSchemaProtocol | None = None,
        action_router: IActionRouterProtocol | None = None,
    ) -> None:
        self._dispatcher = dispatcher
        self._diagnostics = diagnostics
        self._config = config
        self._schema = schema
        self._action_router = action_router

# ─── Block 2: Module Contract ───
    async def route_tool_call(
        self,
        tool_name: ToolName,
        payload: dict[str, Any],
        _tracking_id: RequestId | None = None,
    ) -> dict[str, Any]:
        """Route tool call to correct aggregate.

        FR-MCP-002: Every tool routes to same aggregate as CLI command.
        Divergence from CLI semantics is a defect.
        """
        if tool_name == "execute_command":
            action = payload.get("action", "")
            args = payload.get("args", {})
            if self._action_router is not None:
                return self._action_router.execute_action(str(action), args if isinstance(args, dict) else {})
            if self._dispatcher:
                request = ActionCommandVO(action_name=action, parameters=args)
                return self._dispatcher.execute_action(request)
            raise RuntimeError("Dispatcher aggregate not configured — check container wiring")

        if tool_name == "list_commands":
            if self._schema is not None:
                return {
                    "actions": await self._schema.get_tool_schemas(),
                    "catalog_version": await self._schema.get_catalog_version(),
                }
            if self._dispatcher:
                return self._dispatcher.discover_actions()
            return {}

        if tool_name == "health_check":
            if self._diagnostics:
                return self._diagnostics.get_snapshot()
            return {"health": "ok"}

        if tool_name == "get_config":
            if self._config:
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
        """Validate surface-level input shape.

        FR-MCP-002: Surface validates shape only (recognized, parsed, required fields).
        Semantic validation delegated to dispatcher + owning features.
        """
        errors: list[str] = []

        if not isinstance(payload, dict):
            errors.append("payload must be a dictionary")
            return errors

        if tool_name == "execute_command":
            action = payload.get("action")
            if not action or not str(action).strip():
                errors.append("action is required and must be non-empty")

        if tool_name == "get_config":
            key = payload.get("key")
            if key is not None and not isinstance(key, str):
                errors.append("key must be a string or omitted")

        if tool_name == "help":
            topic = payload.get("topic")
            if topic is not None and not isinstance(topic, str):
                errors.append("topic must be a string or omitted")

        return errors

    async def get_tool_schemas(self) -> list[dict[str, Any]]:
        """Return schemas from the canonical MCP schema provider."""
        if self._schema is not None:
            return await self._schema.get_tool_schemas()
        return [
            {
                "name": "execute_command",
                "description": "Execute ANY BlenderArwaky action via dispatcher aggregate",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "Action name to execute"},
                        "args": {"type": "object", "description": "Action arguments"},
                    },
                    "required": ["action"],
                },
            },
            {
                "name": "list_commands",
                "description": "List all available BlenderArwaky actions",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "domain": {"type": "string", "description": "Filter by domain"},
                    },
                },
            },
            {
                "name": "health_check",
                "description": "Check the health and connectivity of BlenderArwaky",
                "parameters": {"type": "object", "properties": {}},
            },
            {
                "name": "get_config",
                "description": "Retrieve BlenderArwaky configuration settings",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "key": {"type": "string", "description": "Specific config key to retrieve"},
                    },
                },
            },
            {
                "name": "help",
                "description": "Explain how to use Blender Arwaky MCP and CLI tools",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {"type": "string", "description": "overview, mcp, cli, actions, safety, or examples"},
                    },
                },
            },
        ]

    async def get_catalog_version(self) -> str:
        """Return dispatcher catalog version for drift detection."""
        if self._schema is not None:
            return await self._schema.get_catalog_version()
        return "unknown"

# ─── Block 3: Module Helpers ───

def build_help_result(topic: str | None = None) -> dict[str, Any]:
    """Build embedded help from shared static taxonomy constants."""
    from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
    from modules.mcp.src.taxonomy_mcp_constant import CORE_TOOLS, HELP_SECTIONS, HELP_TOPICS

    selected = str(topic or "overview").strip().lower()
    if selected not in HELP_TOPICS:
        return {"error": f"Unknown help topic: {selected}", "available_topics": list(HELP_TOPICS)}
    result: dict[str, Any] = {
        "topic": selected,
        "available_topics": list(HELP_TOPICS),
        "core_tools": list(CORE_TOOLS),
        "content": HELP_SECTIONS[selected],
    }
    if selected == "actions":
        result["actions"] = [
            {"owner": owner, "name": name, "description": str(spec.get("description", name))}
            for owner, actions in sorted(DISPATCHER_ACTION_SCHEMAS.items())
            for name, spec in sorted(actions.items())
        ]
    return result
