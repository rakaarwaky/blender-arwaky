"""Smoke tests for modules/layout."""

from __future__ import annotations

from modules.layout.src import create_layout_feature


class _NoopExecutor:
    async def execute_blender_code(self, _request: object) -> dict[str, object]:
        return {}


def test_layout_module_boots() -> None:
    agg = create_layout_feature(code_executor=_NoopExecutor())
    assert agg is not None
