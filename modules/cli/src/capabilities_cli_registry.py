"""CLI registry capability — thread-safe singleton managing registry.json.

Implements IRegistryProtocol with file-backed state: active entity, PID, port.
Singleton guard and file I/O live here; pure helpers stay in utility_cli_registry.
"""

from __future__ import annotations

import json
import os
import threading

from modules.cli.src.contract_cli_protocol import IRegistryProtocol
from modules.cli.src.taxonomy_cli_constant import REGISTRY_DEFAULT_PORT, REGISTRY_FILE
from modules.cli.src.taxonomy_cli_vo import BlenderPid, CliResultVo, RegistryStateVo
from modules.shared.src.taxonomy_core_vo import FilePath, PortNumber


# ─── Block 1: Module Declaration ───
class Registry(IRegistryProtocol):
    """Thread-safe singleton managing registry.json using Taxonomy VOs."""

    _instance: Registry | None = None
    _lock = threading.Lock()

    def __init__(self, registry_path: str = REGISTRY_FILE) -> None:
        self._path = registry_path
        self._state = RegistryStateVo()
        self._file_lock = threading.Lock()
        self._load()

# ─── Block 2: Module Contract ───
    @classmethod
    def get_instance(cls, registry_path: str = REGISTRY_FILE) -> Registry:
        """Return the process-wide registry singleton, rebinding on path change."""
        if cls._instance is None or cls._instance._path != registry_path:
            with cls._lock:
                if cls._instance is None or cls._instance._path != registry_path:
                    cls._instance = cls(registry_path)
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Clear the module-level singleton so the next access rebinds fresh state."""
        with cls._lock:
            cls._instance = None

    def _load(self) -> None:
        if os.path.exists(self._path):
            try:
                with open(self._path) as f:
                    data = json.load(f)
                self._state = RegistryStateVo(
                    active_entity=data.get("active_entity"),
                    port=int(REGISTRY_DEFAULT_PORT),
                    pid=data.get("pid"),
                )
            except (json.JSONDecodeError, KeyError):
                self._state = RegistryStateVo()

    def _save(self) -> None:
        with self._file_lock:
            data = {"active_entity": self._state.active_entity, "port": self._state.port, "pid": self._state.pid}
            with open(self._path, "w") as f:
                json.dump(data, f, indent=2)

    def get_state(self) -> RegistryStateVo:
        """Return current registry state VO."""
        return self._state

    def get_active(self) -> FilePath | None:
        return self._state.active_entity

    def get_port(self) -> PortNumber:
        return self._state.port

    def get_pid(self) -> BlenderPid | None:
        return self._state.pid

    def is_active(self) -> bool:
        return self._state.active_entity is not None

    def describe(self) -> dict[str, object]:
        """Return a serializable snapshot of the current registry state."""
        return {
            "active_entity": self._state.active_entity,
            "port": int(self._state.port),
            "pid": self._state.pid,
            "is_active": self.is_active(),
            "registry_path": self._path,
        }

    def set_active(self, filepath: FilePath, pid: BlenderPid, port: PortNumber = REGISTRY_DEFAULT_PORT) -> None:
        self._state = RegistryStateVo(active_entity=filepath, port=port, pid=pid)
        self._save()

    def clear(self) -> None:
        self._state = RegistryStateVo()
        self._save()

    def assert_no_active(self) -> CliResultVo | None:
        """Return CliResultVo error if an instance is active, or None if clear."""
        if self._state.active_entity:
            return CliResultVo(
                success=False,
                error=f"Blender is currently active using '{self._state.active_entity}'. Close it first.",
                category="state",
                ref="cli-409",
            )
        return None

    def assert_active(self, filepath: FilePath) -> CliResultVo | None:
        """Return CliResultVo error if active state does not match filepath, or None if valid."""
        if not self._state.active_entity:
            return CliResultVo(
                success=False,
                error="No active Blender instance. Run: blender-arwaky launch-blender --filepath <path>",
                category="state",
                ref="cli-409",
            )
        if self._state.active_entity != filepath:
            return CliResultVo(
                success=False,
                error=f"Entity '{filepath}' is not registered. Active entity: '{self._state.active_entity}'.",
                category="state",
                ref="cli-409",
            )
        return None

# ─── Block 3: Module Helpers ───
def make_registry_from_file(path: FilePath) -> Registry:
    """Return a fresh non-singleton Registry instance bound to an explicit file path.

    Bypasses the module-level singleton so surfaces that must point at a
    non-default registry location do not mutate shared process state.
    """
    instance = object.__new__(Registry)
    instance._path = str(path)
    instance._state = RegistryStateVo()
    instance._file_lock = threading.Lock()
    instance._load()
    return instance
