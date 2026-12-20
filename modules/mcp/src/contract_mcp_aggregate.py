"""Contract: MCP aggregate facade.

Single dispatch entry point over the MCP feature. Callers pass one
MCP-operation request VO and ``execute`` returns the matching result.

The individual operations stay capability seams in
``contract_mcp_protocol``; this aggregate is the one entry point over
the MCP feature.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.mcp.src.taxonomy_mcp_vo import McpOperationRequest, McpOperationResult


class IMcpAggregate(ABC):
    """Aggregate facade for MCP tool exposure, routing, and response formatting."""

    @abstractmethod
    async def execute(self, request: McpOperationRequest) -> McpOperationResult:
        """Dispatch one MCP operation by the request VO type."""
        ...
