"""Sculpting utility: Gateway result parsers.

Stateless functions that normalize raw gateway execution responses
into SculptingMutationVO instances.
"""

from __future__ import annotations

import json
from collections.abc import Mapping

from .taxonomy_sculpting_vo import SculptingMutationVO, SymmetryAxes


def parse_sculpting_mutation_result(
    raw: object,
    *,
    default_object_name: str,
    default_operation: str,
    event_name: str,
) -> SculptingMutationVO:
    """Parse raw gateway response (dict or JSON string) into SculptingMutationVO."""
    payload: Mapping[str, object]
    if isinstance(raw, Mapping):
        payload = raw
    elif isinstance(raw, str):
        text = raw.strip()
        if not text:
            raise RuntimeError("Gateway returned an empty sculpting result")
        try:
            decoded = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Gateway returned invalid JSON sculpting result: {exc}") from exc
        if not isinstance(decoded, Mapping):
            raise RuntimeError("Gateway returned a non-object sculpting result")
        payload = decoded
    else:
        raise RuntimeError("Gateway returned a non-object sculpting result")

    if payload.get("status") == "error" or "error" in payload:
        err_msg = str(payload.get("message") or payload.get("error") or "Sculpting execution failed")
        if "Object not found:" in err_msg or "Object is not a mesh:" in err_msg:
            raise ValueError(err_msg)
        raise RuntimeError(err_msg)

    raw_axes = payload.get("symmetry_axes", (False, False, False))
    if isinstance(raw_axes, (list, tuple)) and len(raw_axes) == 3:
        symmetry_axes = SymmetryAxes((bool(raw_axes[0]), bool(raw_axes[1]), bool(raw_axes[2])))
    else:
        symmetry_axes = SymmetryAxes((False, False, False))

    extracted = payload.get("extracted_object_name")
    if extracted is None or not str(extracted).strip():
        extracted = payload.get("extracted_name")
    extracted_name = str(extracted) if extracted is not None and str(extracted).strip() else None

    return SculptingMutationVO(
        object_name=str(payload.get("object_name", default_object_name)),
        operation=str(payload.get("operation", default_operation)),
        changed=bool(payload.get("changed", False)),
        sculpt_mode_active=bool(payload.get("sculpt_mode_active", False)),
        symmetry_axes=symmetry_axes,
        dyntopo_enabled=bool(payload.get("dyntopo_enabled", False)),
        vertex_count=int(str(payload.get("vertex_count") or 0)),
        face_count=int(str(payload.get("face_count") or 0)),
        extracted_object_name=extracted_name,
        event_name=event_name,
        message=str(payload.get("message", "")),
    )
