"""Plugin operation capability."""

from __future__ import annotations

from .contract_plugin_operation_protocol import PluginOperationProtocol as IPluginOperationProtocol
from .taxonomy_plugin_vo import (
    BlenderVersion,
    PluginActionName,
    PluginCapabilityList,
    PluginDiscoveryVO,
    PluginExecutionVO,
    PluginHealthVO,
    PluginId,
    PluginMessage,
    PluginParameterMap,
)


# ─── Block 1: Module Declaration ───
class PluginOperationCapability(IPluginOperationProtocol):
    """Guard and normalize one provider operation port."""

    def __init__(self, plugin_id: PluginId, provider: PluginOperationProtocol) -> None:
        self._plugin_id = plugin_id
        self._provider = provider

    # ─── Block 2: Module Contract ───
    def discover(self, blender_version: BlenderVersion) -> PluginDiscoveryVO:
        """Return provider discovery state."""
        return self._provider.discover(blender_version)

    def health_check(self) -> PluginHealthVO:
        """Return provider health state."""
        return self._provider.health_check()

    def capabilities(self) -> PluginCapabilityList:
        """Return the provider allow-list."""
        return self._provider.capabilities()

    def execute(
        self,
        action: PluginActionName,
        params: PluginParameterMap,
    ) -> PluginExecutionVO:
        """Execute only an action explicitly declared by the provider."""
        if action not in self.capabilities():
            return PluginExecutionVO(
                plugin_id=self._plugin_id,
                action=action,
                success=False,
                message=PluginMessage("plugin capability is not declared"),
            )
# ─── Block 3: Module Helpers ───
        return self._provider.execute(action, params)
