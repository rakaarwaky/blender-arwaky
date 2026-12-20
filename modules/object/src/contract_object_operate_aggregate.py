"""Contract: Object aggregate facade.

Single dispatch entry point over the object feature. Callers pass one
object-operation request VO — a union of the operation request VOs declared
in ``taxonomy_object_vo`` — and ``execute`` returns the matching result.

The individual operations stay capability seams in
``contract_object_protocol``; this aggregate is the one entry point over
the object feature.

Aggregates all object operations into a single facade that the Agent
layer consumes. Surface layer depends on this aggregate.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_object_vo import (
    ObjectOperationRequest,
    ObjectOperationResult,
)


class IObjectOperateAggregate(ABC):
    """Aggregate facade for object-level manipulation in Blender.

    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_object_protocol``.
    """

    @abstractmethod
    async def execute(self, request: ObjectOperationRequest) -> ObjectOperationResult:
        """Dispatch one object operation by the request VO type."""
        ...
