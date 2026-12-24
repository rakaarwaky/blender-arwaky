"""Stateless shading validation and gateway response parsing helpers."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence

from modules.shading.src.taxonomy_shading_constant import (
    MAX_LIST_LIMIT,
    MAX_MATERIAL_NAME_LENGTH,
    MAX_SLOT_INDEX,
)


def validate_material_name(name: object, label: str = "material_name") -> str:
    """Validate that a material or node name is a non-empty string within length bounds."""
    if not isinstance(name, str):
        raise ValueError(f"{label} must be a non-empty string")
    cleaned = name.strip()
    if not cleaned:
        raise ValueError(f"{label} must not be empty")
    if len(cleaned) > MAX_MATERIAL_NAME_LENGTH:
        raise ValueError(f"{label} must not exceed {MAX_MATERIAL_NAME_LENGTH} characters")
    return cleaned


def validate_limit(limit: int) -> int:
    """Validate bounded list/inspection limit."""
    parsed = int(limit)
    if not 1 <= parsed <= MAX_LIST_LIMIT:
        raise ValueError(f"limit must be between 1 and {MAX_LIST_LIMIT}")
    return parsed


def validate_slot_index(slot_index: int) -> int:
    """Validate bounded material slot index."""
    idx = int(slot_index)
    if not 0 <= idx <= MAX_SLOT_INDEX:
        raise ValueError(f"slot_index must be between 0 and {MAX_SLOT_INDEX}")
    return idx


def extract_details(payload: Mapping[str, object]) -> dict[str, object]:
    """Extract a dict[str, object] from payload['details']."""
    raw = payload.get("details")
    if isinstance(raw, Mapping):
        return {str(k): v for k, v in raw.items()}
    return {}


def extract_records(payload: Mapping[str, object], key: str) -> tuple[dict[str, object], ...]:
    """Extract a tuple of dict records from payload[key]."""
    raw = payload.get(key)
    if isinstance(raw, Sequence) and not isinstance(raw, (str, bytes)):
        return tuple({str(k): v for k, v in item.items()} for item in raw if isinstance(item, Mapping))
    return ()


def extract_int(payload: Mapping[str, object], key: str, default: int | None = None) -> int | None:
    """Extract an optional integer value from a mapping payload."""
    raw = payload.get(key)
    if raw is None or isinstance(raw, bool):
        return default
    if isinstance(raw, int):
        return raw
    if isinstance(raw, (float, str)):
        return int(raw)
    return default


def extract_str(payload: Mapping[str, object], key: str) -> str | None:
    """Extract an optional string value from a mapping payload."""
    raw = payload.get(key)
    return None if raw is None else str(raw)


def validate_unit_scalar(value: float, label: str) -> float:
    """Validate a finite scalar in [0.0, 1.0]."""
    scalar = float(value)
    if not math.isfinite(scalar) or not 0.0 <= scalar <= 1.0:
        raise ValueError(f"{label} must be a finite number in [0.0, 1.0]")
    return scalar


def validate_rgba(color: Sequence[float], label: str = "base_color") -> tuple[float, float, float, float]:
    """Validate and normalize an RGB or RGBA color with finite channels in [0.0, 1.0]."""
    values = [float(channel) for channel in color]
    if len(values) == 3:
        values.append(1.0)
    if len(values) != 4:
        raise ValueError(f"{label} must contain 3 or 4 color channels")
    for idx, channel in enumerate(values):
        if not math.isfinite(channel) or not 0.0 <= channel <= 1.0:
            raise ValueError(f"{label}[{idx}] must be a finite number in [0.0, 1.0]")
    return (values[0], values[1], values[2], values[3])


def parse_gateway_mapping(raw: object) -> Mapping[str, object]:
    """Normalize a gateway execute_blender_code response into a Mapping."""
    if isinstance(raw, Mapping):
        if "executed" in raw:
            if not raw.get("executed", False):
                raise RuntimeError(str(raw.get("error") or "Blender shading execution failed"))
            inner = raw.get("result")
            if isinstance(inner, Mapping):
                return inner
            if isinstance(inner, str) and inner.strip():
                parsed = json.loads(inner)
                if isinstance(parsed, Mapping):
                    return parsed
            raise RuntimeError("Gateway returned a non-object shading result")
        return raw

    data = getattr(raw, "data", None)
    if isinstance(data, Mapping):
        return data
    if isinstance(data, str) and data.strip():
        parsed = json.loads(data)
        if isinstance(parsed, Mapping):
            return parsed
    raise RuntimeError("Gateway returned a non-object shading result")
