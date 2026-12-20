"""Agent: MCP orchestration.

Composes the MCP capability seams (schema, routing, response) behind one
aggregate facade. Holds no mutable state beyond the injected protocols and
performs no I/O or domain computation of its own.
"""

from __future__ import annotations

import logging

from modules.mcp.src.contract_mcp_aggregate import IMcpAggregate
from modules.mcp.src.contract_mcp_protocol import (
    IMcpResponseProtocol,
    IMcpRoutingProtocol,
    IMcpSchemaProtocol,
)
from modules.mcp.src.taxonomy_mcp_vo import (
    McpFormatResponseRequest,
    McpGetCatalogVersionRequest,
    McpGetToolSchemasRequest,
    McpOperationResult,
    McpRouteToolCallRequest,
)
from modules.shared.src.taxonomy_core_vo import RequestId, ToolName

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class McpOrchestrator(IMcpAggregate):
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
    async def execute(self, request: object) -> McpOperationResult:
        """Dispatch one MCP operation by the request VO type (AES402)."""
        if isinstance(request, McpGetToolSchemasRequest):
            return await self.get_tool_schemas()
        if isinstance(request, McpGetCatalogVersionRequest):
            return await self.get_catalog_version()
        if isinstance(request, McpRouteToolCallRequest):
            return await self.route_tool_call(request.tool_name, request.payload, request.tracking_id)
        if isinstance(request, McpFormatResponseRequest):
            return await self.format_response(request.result, request.tool_name, request.tracking_id, request.error_category)
        raise ValueError(f"Unknown MCP operation request: {type(request).__name__}")

    async def get_tool_schemas(self) -> list[dict[str, object]]:
        """Expose the public tool schemas (FR-MCP-001)."""
        return await self._schema.get_tool_schemas()

    async def get_catalog_version(self) -> str:
        """Expose the dispatcher catalog version for drift detection (FR-MCP-001)."""
        return await self._schema.get_catalog_version()

    async def route_tool_call(
        self,
        tool_name: ToolName,
        payload: dict[str, object],
        tracking_id: RequestId | None = None,
    ) -> dict[str, object]:
        """Route a tool call to its owning aggregate (FR-MCP-002)."""
        return await self._routing.route_tool_call(tool_name, payload, tracking_id)

    async def format_response(
        self,
        result: object,
        tool_name: ToolName,
        tracking_id: RequestId | None = None,
        error_category: str | None = None,
    ) -> dict[str, object]:
        """Format an aggregate outcome into the MCP envelope (FR-MCP-003)."""
        return await self._response.format_response(result, tool_name, tracking_id, error_category)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "McpOrchestrator()"
