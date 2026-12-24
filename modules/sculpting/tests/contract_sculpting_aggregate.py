"""Contract tests for modules/sculpting aggregate and DI container."""

from __future__ import annotations

from modules.sculpting.src.contract_sculpting_aggregate import ISculptingAggregate
from modules.sculpting.src.contract_sculpting_protocol import (
    ISculptingBrushProtocol,
    ISculptingDyntopoProtocol,
    ISculptingFaceSetProtocol,
    ISculptingMaskProtocol,
    ISculptingModeProtocol,
    ISculptingRemeshProtocol,
)
from modules.sculpting.src.root_sculpting_container import create_sculpting_container


class _DummyExecutor:
    async def execute_blender_code(self, code: str) -> dict[str, object]:
        return {"changed": True, "code": code}


def test_sculpting_aggregate_implements_all_six_protocols() -> None:
    container = create_sculpting_container(_DummyExecutor())
    orchestrator = container.get_orchestrator()

    assert isinstance(orchestrator, ISculptingAggregate)
    assert isinstance(orchestrator, ISculptingModeProtocol)
    assert isinstance(orchestrator, ISculptingBrushProtocol)
    assert isinstance(orchestrator, ISculptingDyntopoProtocol)
    assert isinstance(orchestrator, ISculptingRemeshProtocol)
    assert isinstance(orchestrator, ISculptingMaskProtocol)
    assert isinstance(orchestrator, ISculptingFaceSetProtocol)
    assert container.aggregate is orchestrator


def test_sculpting_container_singleton_and_shutdown() -> None:
    container = create_sculpting_container(_DummyExecutor())
    first = container.get_orchestrator()
    second = container.get_orchestrator()
    assert first is second

    container.shutdown()
    third = container.get_orchestrator()
    assert third is not first
