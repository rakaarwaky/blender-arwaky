"""Root: MCP surface composition container.

Wires MCP tool handlers to the MCP server instance via contract protocols.
Provides a single DI entry point so tools depend on contracts, not root containers.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from modules.asset.src.root_asset_container import create_asset_container

if TYPE_CHECKING:
    pass
from modules.config.src.root_config_container import ConfigContainer
from modules.job.src.root_job_container import create_job_feature
from modules.launcher.src.root_launcher_container import create_launcher_feature
from modules.mcp.src.capabilities_mcp_formatter import McpResponseImpl
from modules.mcp.src.capabilities_routing_proxy import McpRoutingImpl
from modules.mcp.src.capabilities_schema_provider import McpSchemaImpl
from modules.mcp.src.contract_mcp_protocol import (
    IMcpResponseProtocol,
    IMcpRoutingProtocol,
    IMcpSchemaProtocol,
)
from modules.security.src.root_security_container import create_security_feature

logger = logging.getLogger("BlenderMCPServer")


class McpContainer:
    """Dependency injection container for the MCP surface module.

    Provides contract-protocol instances to tool handlers.
    """

    def __init__(self) -> None:
        self._routing: IMcpRoutingProtocol | None = None
        self._schema: IMcpSchemaProtocol | None = None
        self._response: IMcpResponseProtocol | None = None
        self._asset = None
        self._wired: bool = False

    def wire(self) -> None:
        """Wire MCP surface to contract protocols."""
        if self._wired:
            return

        logger.info("Wiring MCP surface module")

        # Create protocol implementations backed by canonical feature contracts.
        schema = McpSchemaImpl()
        config = ConfigContainer().build()
        security = create_security_feature()
        asset = create_asset_container(
            security_validator=security,
            security_supervisor=security,
            config_getter=config,
        ).get_orchestrator()
        from modules.cli.src.surface_cli_action_router import CliActionRouter
        from modules.dispatcher.src.root_dispatcher_container import create_dispatcher_feature

        dispatcher = create_dispatcher_feature(job_lifecycle=create_job_feature())
        action_router = CliActionRouter(
            create_launcher_feature(),
            job=create_job_feature(),
            config=config,
            security=security,
            asset=asset,
            dispatcher=dispatcher,
        )
        self._routing = McpRoutingImpl(schema=schema, action_router=action_router)

        async def redact_text(text: str) -> str:
            from modules.security.src.taxonomy_security_vo import RedactionVO

            result = await security.redact(RedactionVO(text=text))
            return "[REDACTION_FAILED]" if result.failed else result.redacted_text

        catalog_version = schema.catalog_version()
        self._schema = schema
        self._response = McpResponseImpl(catalog_version=catalog_version, redaction_policy=redact_text)
        self._asset = asset

        self._wired = True
        logger.info("MCP surface module wired successfully")

    @property
    def routing(self) -> IMcpRoutingProtocol:
        if not self._wired or self._routing is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._routing

    @property
    def schema(self) -> IMcpSchemaProtocol:
        if not self._wired or self._schema is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._schema

    @property
    def asset(self):
        if not self._wired or self._asset is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._asset

    @property
    def response(self) -> IMcpResponseProtocol:
        if not self._wired or self._response is None:
            raise RuntimeError("McpContainer not wired — call wire() first")
        return self._response


def create_mcp_feature() -> McpContainer:
    """Factory function to create and wire the MCP surface module."""
    container = McpContainer()
    container.wire()
    return container
