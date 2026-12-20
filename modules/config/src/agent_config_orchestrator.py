"""Agent: Config orchestrator.

Coordinates configuration loading, retrieval, workspace resolution,
metadata, and redaction through IConfigAggregate.

Orchestration only — delegates all business logic to capabilities
via protocol interfaces. Owns the bounded event ring buffer (T-09)
since config has exactly 5 capabilities mapped 1:1 to FR-CFG-001..005.
"""

from __future__ import annotations

import json
import logging
from collections import deque
from dataclasses import asdict

from modules.config.src.contract_config_aggregate import DEFAULT_CONFIG_EVENT_LIMIT, IConfigAggregate
from modules.config.src.contract_config_protocol import (
    IRedactionRulesProtocol,
    ISettingsLoaderProtocol,
    ISettingsMetadataProtocol,
    ISettingsRetrieverProtocol,
    IWorkspaceResolverProtocol,
)
from modules.config.src.taxonomy_config_constant import EVENT_RING_BUFFER_SIZE
from modules.config.src.taxonomy_config_error import ConfigValidationError
from modules.config.src.taxonomy_config_event import (
    SettingsLoadedEvent,
    SettingsReloadEvent,
    SettingsValidationWarningEvent,
    WorkspaceResolvedEvent,
)
from modules.config.src.taxonomy_config_vo import (
    DEFAULT_CONFIG_FLOAT,
    DEFAULT_CONFIG_INT,
    DEFAULT_CONFIG_STRING,
    ConfigEventLimit,
    ConfigEventLimitRequest,
    ConfigFloatValue,
    ConfigIntValue,
    ConfigLoadRequest,
    ConfigOperationRequest,
    ConfigOperationResult,
    ConfigRedactRequest,
    ConfigRetrieveRequest,
    ConfigSetRequest,
    ConfigStringValue,
    ConfigWorkspaceRequest,
    EventPayload,
    RedactionRule,
    SettingsData,
    SettingsOverrides,
    SettingsSnapshot,
    SettingsValue,
    WorkspacePath,
)
from modules.shared.src.taxonomy_core_vo import ConfigMetadata, ConfigPath

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class ConfigOrchestrator(IConfigAggregate):
    """Orchestrator for the config feature.

    Coordinates capabilities through protocol interfaces.
    Zero I/O, zero business logic, zero domain computation.
    """

    def __init__(
        self,
        loader: ISettingsLoaderProtocol,
        retriever: ISettingsRetrieverProtocol,
        workspace_resolver: IWorkspaceResolverProtocol,
        metadata_provider: ISettingsMetadataProtocol,
        redaction_rules: IRedactionRulesProtocol,
    ) -> None:
        self._loader = loader
        self._retriever = retriever
        self._workspace_resolver = workspace_resolver
        self._metadata_provider = metadata_provider
        self._redaction_rules = redaction_rules
        self._event_buffer: deque[EventPayload] = deque(maxlen=EVENT_RING_BUFFER_SIZE)

    # ─── Block 2: Module Contract ───
    def execute(
        self,
        request: ConfigOperationRequest,
    ) -> ConfigOperationResult | ConfigMetadata | SettingsSnapshot:
        """Dispatch one config operation by request VO type."""
        if isinstance(request, ConfigLoadRequest):
            return self.load(request.path, request.overrides)
        if isinstance(request, ConfigRetrieveRequest):
            return self._dispatch_retrieve(request)
        if isinstance(request, ConfigSetRequest):
            return self.set_config(request.path, request.value)
        if isinstance(request, ConfigRedactRequest):
            return self._dispatch_redact(request)
        if isinstance(request, ConfigWorkspaceRequest):
            return self.resolve_workspace()
        if isinstance(request, ConfigEventLimitRequest):
            return self._dispatch_events_metadata(request)
        raise ConfigValidationError(f"Unsupported config operation request type: {type(request).__name__}")

    def _dispatch_retrieve(self, request: ConfigRetrieveRequest) -> ConfigOperationResult:
        accessor = str(request.accessor)
        default = request.default
        if accessor == "string":
            return self.get_string(
                request.path, ConfigStringValue(str(default)) if default is not None else DEFAULT_CONFIG_STRING
            )
        if accessor == "int":
            return self.get_int(
                request.path,
                ConfigIntValue(int(default))
                if isinstance(default, (int, float)) and not isinstance(default, bool)
                else DEFAULT_CONFIG_INT,
            )
        if accessor == "float":
            return self.get_float(
                request.path,
                ConfigFloatValue(float(default))
                if isinstance(default, (int, float)) and not isinstance(default, bool)
                else DEFAULT_CONFIG_FLOAT,
            )
        if accessor == "bool":
            return self.get_bool(request.path, bool(default) if default is not None else False)
        return self.get(request.path, default)

    def _dispatch_redact(self, request: ConfigRedactRequest) -> RedactionRule | SettingsData:
        if request.include_rule:
            return self.get_redaction_rule()
        return self.redact_dict(request.data if request.data is not None else {})

    def _dispatch_events_metadata(
        self, request: ConfigEventLimitRequest
    ) -> ConfigMetadata | tuple[EventPayload, ...] | RedactionRule | None:
        operation = str(request.operation)
        if operation == "metadata":
            return self.get_metadata()
        if operation == "redaction_rule":
            return self.get_redaction_rule()
        return self.recent_events(request.limit)

    def _ensure_loaded(self) -> SettingsSnapshot:
        """Lazy-load: populate events on first access."""
        if self._loader.get_last_metadata().source is None:
            snapshot = self._loader.load_settings()
            self._record_event(self._loader.emit_loaded_event())
            validation_ev = self._loader.emit_validation_warning_event()
            if validation_ev is not None:
                self._record_event(validation_ev)
            return snapshot
        return self._loader.load_settings()

    def load(
        self,
        path: ConfigPath | None = None,
        overrides: SettingsOverrides | None = None,
    ) -> SettingsSnapshot:
        """Load settings and record events."""
        snapshot = self._loader.load_settings(path, overrides)
        self._record_event(self._loader.emit_loaded_event())
        validation_ev = self._loader.emit_validation_warning_event()
        if validation_ev is not None:
            self._record_event(validation_ev)
        return snapshot

    def reload(self, path: ConfigPath | None = None) -> SettingsSnapshot:
        """Atomically replace cached snapshot, record reload event."""
        snapshot = self._loader.reload_settings(path)
        self._record_event(self._loader.emit_reload_event())
        return snapshot

    def get_snapshot(self) -> SettingsSnapshot:
        """Return cached snapshot, lazy-loading if needed."""
        return self._ensure_loaded()

    def get(self, path: ConfigPath = "", default: SettingsValue = None) -> SettingsValue:
        """Retrieve value by dot-separated path."""
        return self._retriever.get_value(self.get_snapshot(), path, default)

    def has(self, path: ConfigPath) -> bool:
        """Check if a path exists in settings."""
        return self._retriever.has_value(self.get_snapshot(), path)

    def set_config(self, path: ConfigPath, value: SettingsValue) -> SettingsSnapshot:
        """Persist a typed config value through the loader mutation contract."""
        if self._redaction_rules.get_redaction_rule().matches_key(str(path)):
            raise ConfigValidationError("Secret-like configuration keys cannot be mutated through the CLI")
        return self._loader.set_value(path, value)

    def get_string(self, path: ConfigPath, default: ConfigStringValue = DEFAULT_CONFIG_STRING) -> ConfigStringValue:
        """Retrieve string value."""
        return self._retriever.get_string(self.get_snapshot(), path, default)

    def get_int(self, path: ConfigPath, default: ConfigIntValue = DEFAULT_CONFIG_INT) -> ConfigIntValue:
        """Retrieve integer value."""
        return self._retriever.get_int(self.get_snapshot(), path, default)

    def get_bool(self, path: ConfigPath, default: bool = False) -> bool:
        """Retrieve boolean value."""
        return self._retriever.get_bool(self.get_snapshot(), path, default)

    def get_float(self, path: ConfigPath, default: ConfigFloatValue = DEFAULT_CONFIG_FLOAT) -> ConfigFloatValue:
        """Retrieve float value."""
        return self._retriever.get_float(self.get_snapshot(), path, default)

    def resolve_workspace(self) -> WorkspacePath:
        """Resolve and record workspace resolution event."""
        ws = self._workspace_resolver.resolve()
        self._record_event(self._workspace_resolver.emit_resolved_event(ws))
        return ws

    def get_metadata(self) -> ConfigMetadata | None:
        """Delegate metadata retrieval (reflects latest load)."""
        return self._metadata_provider.get_metadata()

    def recent_events(self, limit: ConfigEventLimit = DEFAULT_CONFIG_EVENT_LIMIT) -> tuple[EventPayload, ...]:
        """Return the most recent config domain events, oldest → newest.

        GIL assumption: CPython's GIL makes ``deque.append`` and
        ``list(deque)`` atomic enough for single-writer / single-reader
        patterns.  No external lock is needed for the bounded ring buffer.
        """
        if limit <= 0:
            return ()
        items = list(self._event_buffer)
        return tuple(items[-limit:])

    def get_redaction_rule(self) -> RedactionRule:
        """Delegate redaction rule retrieval."""
        return self._redaction_rules.get_redaction_rule()

    def redact_dict(self, data: SettingsData) -> SettingsData:
        """Delegate dictionary redaction."""
        return self._redaction_rules.redact_dict(data)

    # ─── Block 3: Module Helpers ───
    def _record_event(
        self,
        event: SettingsLoadedEvent | SettingsReloadEvent | SettingsValidationWarningEvent | WorkspaceResolvedEvent,
    ) -> None:
        """Serialize and store a domain event into the bounded ring buffer."""
        if not hasattr(event, "__dataclass_fields__"):
            logger.warning("Skipping non-dataclass event: %s", type(event).__name__)
            return
        payload = asdict(event)
        # Apply redaction to prevent secret leakage in event logs
        redacted_payload = self._redaction_rules.redact_dict(payload) if isinstance(payload, dict) else payload
        self._event_buffer.append(redacted_payload)
        logger.info("config_event %s", json.dumps(redacted_payload, default=str))

    # ─── Dunder ────────────────────────────────────────────────

    def __repr__(self) -> str:
        return "ConfigOrchestrator()"
