"""Shared test fixtures for modules/modeling."""

from __future__ import annotations

from typing import Any

import pytest


class FakeBlenderExecutor:
    """Mock ICodeExecutionProtocol recording generated code and returning scripted responses."""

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


@pytest.fixture
def fake_executor() -> FakeBlenderExecutor:
    """Provide an empty FakeBlenderExecutor instance."""
    return FakeBlenderExecutor()
