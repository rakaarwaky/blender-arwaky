"""Agent: MCP orchestration.

Composes the MCP capability seams (schema, routing, response) behind one
aggregate facade. Holds no mutable state beyond the injected protocols and
performs no I/O or domain computation of its own.
"""

from __future__ import annotations

import logging
from typing import Any

from modules.shared.src.mcp.contract_mcp_protocol import (
    IMcpResponseProtocol,
    IMcpRoutingProtocol,
    IMcpSchemaProtocol,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class McpOrchestrator:
    """Aggregate facade over the MCP schema, routing, and response capabilities."""

    def __init__(
        self,
        schema: IMcpSchemaProtocol,
        routing: IMcpRoutingProtocol,
        response: IMcpResponseProtocol,
    ) -> None:
        self._schema = schema
        self._routing = routing
        self._response = response

    # ─── Block 2: Module Contract ───
    async def get_tool_schemas(self) -> list[dict[str, Any]]:
        """Expose the public tool schemas (FR-MCP-001)."""
        return await self._schema.get_tool_schemas()

    async def get_catalog_version(self) -> str:
        """Expose the dispatcher catalog version for drift detection (FR-MCP-001)."""
        return await self._schema.get_catalog_version()

    async def route_tool_call(
        self,
        tool_name: Any,
        payload: dict[str, Any],
        tracking_id: Any | None = None,
    ) -> dict[str, Any]:
        """Route a tool call to its owning aggregate (FR-MCP-002)."""
        return await self._routing.route_tool_call(tool_name, payload, tracking_id)

    async def format_response(
        self,
        result: Any,
        tool_name: Any,
        tracking_id: Any | None = None,
        error_category: str | None = None,
    ) -> dict[str, Any]:
        """Format an aggregate outcome into the MCP envelope (FR-MCP-003)."""
        return await self._response.format_response(result, tool_name, tracking_id, error_category)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "McpOrchestrator()"
