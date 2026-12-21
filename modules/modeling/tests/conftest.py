"""Shared test fixtures for modules/modeling."""

from __future__ import annotations

from typing import Any

import pytest


class FakeBlenderExecutor:
    """Mock Blender code executor recording generated code and returning scripted responses."""

    def __init__(self, responses: list[Any] | None = None) -> None:
        self._responses: list[Any] = list(responses or [])
        self.calls: list[str] = []

    async def execute_blender_code(self, code: str) -> Any:
        """Record code and return next scripted response or raise scripted exception."""
        self.calls.append(code)
        if not self._responses:
            return {}
        resp = self._responses.pop(0)
        if isinstance(resp, Exception):
            raise resp
        return resp

    def was_called(self) -> bool:
        """Return True if execute_blender_code was called at least once."""
        return len(self.calls) > 0

    def assert_not_called(self) -> None:
        """Assert that execute_blender_code was never called."""
        assert len(self.calls) == 0, f"Expected no gateway calls, got {len(self.calls)}"

    def assert_code(self, substring: str, call_index: int = 0) -> None:
        """Assert that the recorded code at call_index contains substring."""
        assert call_index < len(self.calls), f"Missing call index {call_index}; calls={len(self.calls)}"
        assert substring in self.calls[call_index], f"Expected {substring!r} in call {call_index}"

    def call_args_matching(self, substring: str) -> list[str]:
        """Return all recorded code strings containing substring."""
        return [call for call in self.calls if substring in call]


@pytest.fixture
def fake_executor() -> FakeBlenderExecutor:
    """Provide an empty FakeBlenderExecutor instance."""
    return FakeBlenderExecutor()
