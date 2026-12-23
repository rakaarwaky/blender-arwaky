"""Acceptance tests for modules/layout FR-Layout-001..007."""

from __future__ import annotations

import json

import pytest

from modules.layout.src import (
    SceneCleanupRequestVO,
    SceneInspectionRequestVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
    create_layout_feature,
)


class _MockBlenderExecutor:
    async def execute_blender_code(self, _request: object) -> dict[str, object]:
        return {
            "output": json.dumps(
                {
                    "scene_name": "Studio",
                    "total_object_count": 1,
                    "scope": "EMPTY_COLLECTIONS",
                    "dry_run": True,
                    "removed_count": 0,
                    "changed": True,
                    "target_name": "VIEW_3D",
                }
            )
        }


@pytest.mark.asyncio
async def test_layout_acceptance_criteria() -> None:
    agg = create_layout_feature(code_executor=_MockBlenderExecutor())

    scene = await agg.get_scene_info(SceneInspectionRequestVO(limit=10))
    assert scene.success is True

    cleanup = await agg.cleanup_scene(SceneCleanupRequestVO(scope="EMPTY_COLLECTIONS", dry_run=True))
    assert cleanup.dry_run is True

    ws = await agg.set_workspace(WorkspaceLayoutRequestVO(workspace_name="Layout"))
    assert ws.success is True

    vp = await agg.set_viewport_shading(ViewportNavigationRequestVO(shading_mode="MATERIAL"))
    assert vp.success is True
