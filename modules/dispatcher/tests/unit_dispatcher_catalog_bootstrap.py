from __future__ import annotations

from modules.dispatcher.src.root_dispatcher_container import DispatcherContainer
from modules.dispatcher.src.taxonomy_action_command_vo import ActionCommandVO


class RecordingRouter:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, object]]] = []

    def execute_action(self, action_name: str, params: dict[str, object]) -> dict[str, object]:
        self.calls.append((action_name, params))
        return {"action": action_name, "parameters": params}


def test_container_bootstraps_canonical_catalog_and_dispatches() -> None:
    router = RecordingRouter()
    container = DispatcherContainer(launcher_action_router=router)
    container.wire()

    result = container.agent.execute_action(ActionCommandVO(action_name="get_scene_info", parameters={}))

    assert result.success is True  # nosec B101
    assert router.calls == [("get_scene_info", {})]  # nosec B101


def test_canonical_catalog_rejects_removed_legacy_action_names() -> None:
    """Every legacy action removed from the dispatcher catalog in PR 17 must be
    rejected by the canonical container before the router is reached."""
    legacy_action_names = [
        "list_scene_objects",
        "get_object_hierarchy",
        "undo",
        "redo",
        "set_material",
        "create_material",
        "set_material_properties",
        "set_material_texture",
        "get_mesh_statistics",
        "validate_mesh",
        "perform_mesh_edit_operation",
        "ensure_mesh_uv_layer",
    ]
    router = RecordingRouter()
    container = DispatcherContainer(launcher_action_router=router)
    container.wire()

    for action_name in legacy_action_names:
        result = container.agent.execute_action(ActionCommandVO(action_name=action_name, parameters={}))
        assert result.success is False, f"legacy action {action_name} must be rejected"  # nosec B101
    assert router.calls == []
