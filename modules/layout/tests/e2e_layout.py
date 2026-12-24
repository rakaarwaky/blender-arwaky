"""E2E lifecycle tests for modules/layout."""

from __future__ import annotations

import json

import pytest

from modules.layout.src import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    ObjectDeletionRequestVO,
    SceneCleanupRequestVO,
    SceneInspectionRequestVO,
    create_layout_feature,
)


class _RecordingExecutor:
    def __init__(self) -> None:
        self.scripts: list[str] = []

    async def execute_blender_code(self, request: object) -> dict[str, object]:
        self.scripts.append(str(getattr(request, "code", request)))
        return {"output": json.dumps({"scene_name": "E2E", "changed": True, "target_name": "Prop"})}


@pytest.mark.asyncio
async def test_layout_end_to_end_lifecycle() -> None:
    executor = _RecordingExecutor()
    agg = create_layout_feature(code_executor=executor)

    await agg.execute(CollectionHierarchyRequestVO(collection_name="Props"))
    await agg.execute(AssetPlacementRequestVO(asset_ref="Prop", collection_name="Props"))
    await agg.execute(SceneInspectionRequestVO(limit=25))
    await agg.execute(ObjectDeletionRequestVO(object_name="Prop", purge_data=True))
    await agg.execute(SceneCleanupRequestVO(scope="ORPHANS", dry_run=False))

    assert len(executor.scripts) == 5
