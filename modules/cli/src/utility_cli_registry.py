"""CLI registry — tracks active Blender instance state via registry.json.

Manages active entity, PID, and port with thread-safe singleton access using Taxonomy VOs.
"""

from __future__ import annotations

import json
import os
import threading

from modules.cli.src.contract_cli_protocol import IRegistryProtocol
from modules.cli.src.taxonomy_cli_constant import REGISTRY_DEFAULT_PORT
from modules.cli.src.taxonomy_cli_vo import BlenderPid, CliResultVo, RegistryStateVo
from modules.shared.src.taxonomy_core_vo import FilePath, PortNumber

REGISTRY_FILE = "registry.json"
DEFAULT_PORT = 9876


# ─── Block 1: Module Declaration ───
class Registry(IRegistryProtocol):
    """Thread-safe singleton managing registry.json using Taxonomy VOs."""

    _instance: Registry | None = None
    _lock = threading.Lock()

    @classmethod
    def __new__(cls, registry_path: str = REGISTRY_FILE) -> Registry:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._path = registry_path
                    instance._state = RegistryStateVo()
                    instance._file_lock = threading.Lock()
                    instance._load()
                    cls._instance = instance
        return cls._instance

# ─── Block 2: Module Contract ───
    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = None

    def _load(self) -> None:
        if os.path.exists(self._path):
            try:
                with open(self._path) as f:
                    data = json.load(f)
                self._state = RegistryStateVo(
                    active_entity=data.get("active_entity"),
                    port=data.get("port", DEFAULT_PORT),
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
        """Return a serializable snapshot of the current registry state.

        Used by diagnostics and debug surfaces that need a stable, read-only
        view of the active Blender instance registration.
        """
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
def describe_state_vo(state: RegistryStateVo, path: str = REGISTRY_FILE) -> dict[str, object]:
    """Describe a registry state VO in a stable, serialisable mapping.

    Keys: active_entity, port, pid, active, path.
    Used by diagnostics that need a plain-dict view without mutating the live registry.
    """
    return {
        "active_entity": state.active_entity,
        "port": int(state.port),
        "pid": state.pid,
        "active": state.active_entity is not None,
        "path": path,
    }


def registry_from_file(path: FilePath) -> Registry:
    """Return a Registry instance bound to an explicit registry file path.

    Does not mutate the module-level singleton; used by surfaces that must
    point at a non-default registry location.
    """
    instance = Registry.__new__(Registry)
    instance._path = str(path)
    instance._state = RegistryStateVo()
    instance._file_lock = threading.Lock()
    instance._load()
    return instance


def registry_state_summary(registry: Registry) -> str:
    """Return a one-line human-readable summary of the active registry state."""
    state = registry.get_state()
    if state.active_entity is None:
        return "no active Blender instance"
    return f"active: {state.active_entity} port={registry.get_port()} pid={registry.get_pid()}"

def is_registry_file_valid(path: str) -> bool:
    """Return True when *path* exists and contains valid JSON with required keys.

    A registry file that cannot be parsed or that omits the port key is
    treated as invalid so callers can fail fast instead of silently using
    defaults.
    """
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and "port" in data


def normalise_registry_data(raw: dict[str, object]) -> dict[str, object]:
    """Coerce a parsed registry payload to the canonical registry shape.

    Missing keys are filled with defaults so that a partially written file
    still yields a usable :class:`RegistryStateVo`.
    """
    return {
        "active_entity": raw.get("active_entity"),
        "port": raw.get("port", DEFAULT_PORT),
        "pid": raw.get("pid"),
    }


def registry_round_trip(raw: dict[str, object]) -> RegistryStateVo:
    """Normalise then materialise a registry payload into a fresh VO.

    This is the pure, in-memory path used by tests that must not touch the
    filesystem or the module singleton.
    """
    normalised = normalise_registry_data(raw)
    return RegistryStateVo(
        active_entity=normalised.get("active_entity"),
        port=PortNumber(int(normalised.get("port", DEFAULT_PORT))),
        pid=BlenderPid(int(normalised["pid"])) if normalised.get("pid") is not None else None,
    )

