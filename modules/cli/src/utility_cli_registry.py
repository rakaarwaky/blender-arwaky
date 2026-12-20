"""CLI registry pure helpers — serialisation and state summarisation.

Stateless module-level functions over RegistryStateVo; no I/O, no class.
The live Registry implementation lives in capabilities_cli_registry.
"""

from __future__ import annotations

import json

from modules.cli.src.taxonomy_cli_constant import REGISTRY_DEFAULT_PORT, REGISTRY_FILE
from modules.cli.src.taxonomy_cli_vo import BlenderPid, RegistryStateVo
from modules.shared.src.taxonomy_core_vo import PortNumber

DEFAULT_PORT = int(REGISTRY_DEFAULT_PORT)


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
    still yields a usable RegistryStateVo.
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


def registry_state_summary(registry_state: RegistryStateVo, port: PortNumber | None, pid: BlenderPid | None) -> str:
    """Return a one-line human-readable summary of the active registry state."""
    if registry_state.active_entity is None:
        return "no active Blender instance"
    return f"active: {registry_state.active_entity} port={port} pid={pid}"
