"""Aggregate contract for the plugin feature.

Single dispatch entry point over the plugin feature. Callers pass one
plugin-operation request VO — a union of the operation request VOs declared
in ``taxonomy_plugin_vo`` — and ``execute`` returns the matching result.

The individual operations stay capability seams in
``contract_plugin_protocol``; this aggregate is the one entry point over
the plugin feature.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_plugin_vo import (
    PluginOperationRequest,
    PluginOperationResult,
)


class PluginAggregate(ABC):
    """Stable facade for plugin discovery and declared operations.

    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_plugin_protocol``.
    """

    @abstractmethod
    def execute(self, request: PluginOperationRequest) -> PluginOperationResult:
        """Dispatch one plugin operation by the request VO type."""
        ...
