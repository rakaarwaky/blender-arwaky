"""Modeling taxonomy events."""

from __future__ import annotations

from dataclasses import dataclass

from modules.shared.src.taxonomy_core_vo import ObjectName, Prompt, SuccessFlag

from .taxonomy_modeling_constant import EVENT_MESH_INSPECTED


@dataclass(frozen=True)
class ModelingOperationEvent:
    """Domain event emitted when a modeling operation completes."""

    event_name: str = EVENT_MESH_INSPECTED
    object_name: ObjectName | str = ""
    operation: str = ""
    changed: SuccessFlag | bool = False
    message: Prompt | str = ""
