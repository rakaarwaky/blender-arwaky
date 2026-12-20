"""Contract: Config feature protocols (FR-CFG-001..FR-CFG-005).

Merged protocol definitions for the config feature:
- Settings loader (FR-CFG-001)
- Settings retriever (FR-CFG-002)
- Workspace resolver (FR-CFG-003)
- Settings metadata (FR-CFG-004)
- Redaction rules (FR-CFG-005)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Protocol

from modules.shared.src.taxonomy_core_vo import (
    ConfigMetadata,
    ConfigPath,
)

from .taxonomy_config_event import (
    SettingsLoadedEvent,
    SettingsReloadEvent,
    SettingsValidationWarningEvent,
    WorkspaceResolvedEvent,
)
from .taxonomy_config_vo import (
    DEFAULT_CONFIG_FLOAT,
    DEFAULT_CONFIG_INT,
    DEFAULT_CONFIG_STRING,
    ConfigFloatValue,
    ConfigIntValue,
    ConfigStringValue,
    EventPayload,
    RedactionRule,
    SettingsData,
    SettingsSnapshot,
    SettingsValue,
    WorkspacePath,
)


class ISettingsLoaderProtocol(ABC):
    """Protocol for loading and applying settings (FR-CFG-001)."""

    @abstractmethod
    def load_settings(
        self,
        path: ConfigPath | None = None,
        overrides: Mapping[str, SettingsValue] | None = None,
    ) -> SettingsSnapshot:
        """Load settings from all sources, apply precedence, validate, return immutable snapshot."""
        ...

    @abstractmethod
    def reload_settings(self, path: ConfigPath | None = None) -> SettingsSnapshot:
        """Atomically replace cached snapshot. Retains previous valid snapshot on failure (permissive)."""
        ...

    @abstractmethod
    def set_value(
        self,
        path: ConfigPath,
        value: SettingsValue,
        config_path: ConfigPath | None = None,
    ) -> SettingsSnapshot:
        """Validate and atomically persist a typed dotted-path value."""
        ...

    @abstractmethod
    def get_last_metadata(self) -> ConfigMetadata:
        """Return metadata from the most recent successful load."""
        ...

    @abstractmethod
    def emit_loaded_event(self) -> SettingsLoadedEvent:
        """Build a settings-loaded event payload from the most recent load metadata."""
        ...

    @abstractmethod
    def emit_reload_event(self) -> SettingsReloadEvent:
        """Build a settings-reload event payload from the most recent load metadata."""
        ...

    @abstractmethod
    def emit_validation_warning_event(self) -> SettingsValidationWarningEvent | None:
        """Return warning event when permissive-mode warnings exist, else None."""
        ...


class ISettingsRetrieverProtocol(ABC):
    """Protocol for retrieving settings values (FR-CFG-002)."""

    @abstractmethod
    def get_value(
        self,
        snapshot: SettingsSnapshot,
        path: ConfigPath,
        default: SettingsValue = None,
    ) -> SettingsValue:
        """Retrieve a value by dot-separated path."""
        ...

    @abstractmethod
    def has_value(self, snapshot: SettingsSnapshot, path: ConfigPath) -> bool:
        """Check if a dot-separated path exists in the snapshot."""
        ...

    @abstractmethod
    def get_string(
        self,
        snapshot: SettingsSnapshot,
        path: ConfigPath,
        default: ConfigStringValue = DEFAULT_CONFIG_STRING,
    ) -> ConfigStringValue:
        """Retrieve a string value. Returns default on type mismatch."""
        ...

    @abstractmethod
    def get_int(
        self,
        snapshot: SettingsSnapshot,
        path: ConfigPath,
        default: ConfigIntValue = DEFAULT_CONFIG_INT,
    ) -> ConfigIntValue:
        """Retrieve an integer value. Returns default on type mismatch."""
        ...

    @abstractmethod
    def get_bool(self, snapshot: SettingsSnapshot, path: ConfigPath, default: bool = False) -> bool:
        """Retrieve a boolean value. Returns default on type mismatch."""
        ...

    @abstractmethod
    def get_float(
        self,
        snapshot: SettingsSnapshot,
        path: ConfigPath,
        default: ConfigFloatValue = DEFAULT_CONFIG_FLOAT,
    ) -> ConfigFloatValue:
        """Retrieve a float value. Returns default on type mismatch."""
        ...


class IWorkspaceResolverProtocol(ABC):
    """Protocol for resolving project workspace directory (FR-CFG-003)."""

    @abstractmethod
    def resolve(self) -> WorkspacePath:
        """Resolve workspace using deterministic strategy order. Returns first valid candidate."""
        ...

    @abstractmethod
    def emit_resolved_event(self, workspace: WorkspacePath) -> WorkspaceResolvedEvent:
        """Build a workspace-resolved event payload."""
        ...


class _IMetadataSource(Protocol):
    """Protocol for providing ConfigMetadata (FR-CFG-004).

    Replaces primitive Callable type with a proper protocol for DI inversion.
    Implemented by SettingsLoaderCapability.get_last_metadata bound method.
    """

    def __call__(self) -> ConfigMetadata: ...


class ISettingsMetadataProtocol(ABC):
    """Protocol for providing settings metadata (FR-CFG-004)."""

    @abstractmethod
    def get_metadata(self) -> ConfigMetadata:
        """Return current settings metadata. Must not leak secret values."""
        ...

    @abstractmethod
    def to_safe_dict(self, metadata: ConfigMetadata) -> EventPayload:
        """Serialize metadata for diagnostics. Secrets excluded, safe for MCP/CLI output."""
        ...


class IRedactionRulesProtocol(ABC):
    """Protocol for providing redaction rules (FR-CFG-005)."""

    @abstractmethod
    def get_redaction_rule(self) -> RedactionRule:
        """Return the authoritative redaction rule for sensitive key detection."""
        ...

    @abstractmethod
    def redact_value(self, key: ConfigPath, value: SettingsValue) -> SettingsValue:
        """Redact a value if its key matches a sensitive pattern."""
        ...

    @abstractmethod
    def redact_dict(self, data: SettingsData) -> SettingsData:
        """Recursively redact all sensitive values in a dictionary."""
        ...
