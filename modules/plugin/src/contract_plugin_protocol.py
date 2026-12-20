"""Plugin domain contract: protocol interfaces.

Merged from:
- contract_plugin_operation_protocol (provider operation port)
- contract_plugin_package_protocol (safe package lifecycle operations)
- contract_plugin_registry_protocol (registered operation provider resolution)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_plugin_vo import (
    BlenderVersion,
    PluginActionName,
    PluginCapabilityId,
    PluginCapabilityList,
    PluginDiscoveryVO,
    PluginExecutionVO,
    PluginHealthVO,
    PluginId,
    PluginIdList,
    PluginPackageRequestVO,
    PluginPackageResultVO,
    PluginParameterMap,
    PluginRegistrationVO,
)


class PluginOperationProtocol(ABC):
    """Provider operation port implemented by a capability."""

    @abstractmethod
    def discover(self, blender_version: BlenderVersion) -> PluginDiscoveryVO:
        """Discover provider availability and compatibility."""
        ...

    @abstractmethod
    def health_check(self) -> PluginHealthVO:
        """Return the provider health state."""
        ...

    @abstractmethod
    def capabilities(self) -> PluginCapabilityList:
        """Return explicitly declared provider capability identifiers."""
        ...

    @abstractmethod
    def execute(
        self,
        action: PluginActionName,
        params: PluginParameterMap,
    ) -> PluginExecutionVO:
        """Execute one declared operation."""
        ...


# Backward-compatible alias for AES403 naming convention.
IPluginOperationProtocol = PluginOperationProtocol


class PluginPackageProtocol(ABC):
    """Port for controlled package acquisition and lifecycle operations."""

    @abstractmethod
    def execute(
        self,
        action: PluginActionName,
        request: PluginPackageRequestVO,
    ) -> PluginPackageResultVO:
        """Execute one explicitly declared package lifecycle action."""
        ...


class PluginRegistryProtocol(ABC):
    """Registry port consumed by the plugin aggregate and orchestrator."""

    @abstractmethod
    def register(
        self,
        plugin_id: PluginId,
        operation: PluginOperationProtocol,
    ) -> PluginRegistrationVO:
        """Register one operation provider."""
        ...

    @abstractmethod
    def unregister(self, plugin_id: PluginId) -> PluginRegistrationVO:
        """Remove one provider from the registry."""
        ...

    @abstractmethod
    def discover(self, blender_version: BlenderVersion) -> tuple[PluginDiscoveryVO, ...]:
        """Discover every registered provider against the requested Blender version."""
        ...

    @abstractmethod
    def list_plugin_ids(self) -> PluginIdList:
        """Return registered provider identifiers."""
        ...

    @abstractmethod
    def resolve_provider_id(self, operation: PluginOperationProtocol) -> PluginId | None:
        """Return the registered provider identifier for an operation instance."""
        ...

    @abstractmethod
    def resolve(
        self,
        capability_id: PluginCapabilityId,
    ) -> PluginOperationProtocol | None:
        """Resolve a provider for one declared capability."""
        ...

    @abstractmethod
    def list_capabilities(self) -> PluginCapabilityList:
        """Return all declared capability identifiers."""
        ...

    @abstractmethod
    def health_check(self) -> tuple[PluginHealthVO, ...]:
        """Return health for all registered providers."""
        ...
