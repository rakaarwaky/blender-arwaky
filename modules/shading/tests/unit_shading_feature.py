"""Unit and integration tests for modules/shading (FR-Shading-001..005)."""

from __future__ import annotations

import json
import math
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.dispatcher.src.taxonomy_shading_action_constant import SHADING_ACTION_SCHEMAS
from modules.gateway.src.capabilities_socket_client import BlenderCodeExecutorAdapter
from modules.mcp.src.root_mcp_container import create_mcp_feature
from modules.object.src.contract_object_protocol import ISetMaterialProtocol
from modules.shading.src.contract_shading_aggregate import IShadingAggregate
from modules.shading.src.root_shading_container import ShadingContainer, create_shading_feature
from modules.shading.src.taxonomy_shading_constant import (
    EMISSION_STRENGTH_MAX,
    MAX_LIST_LIMIT,
    MAX_MATERIAL_NAME_LENGTH,
    MAX_SHADER_NODES,
    MAX_SLOT_INDEX,
)
from modules.shading.src.taxonomy_shading_vo import (
    LightLinkingRequestVO,
    MaterialManagementRequestVO,
    MaterialSlotRequestVO,
    ShaderGraphRequestVO,
    SurfaceBsdfRequestVO,
)
from modules.shading.src.utility_shading_helper import (
    extract_details,
    extract_int,
    extract_records,
    extract_str,
    parse_gateway_mapping,
    validate_limit,
    validate_material_name,
    validate_rgba,
    validate_slot_index,
)


class FakeGateway:
    """In-memory fake gateway returning Mapping or JSON-wrapped executed payloads."""

    def __init__(self, result: object) -> None:
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str) -> object:
        self.codes.append(code)
        return self.result


def _assert_no_unreplaced_tokens(code: str) -> None:
    for token in (
        "__MATERIAL_NAME__",
        "__SOURCE_NAME__",
        "__LIMIT__",
        "__OBJECT_NAME__",
        "__SLOT_INDEX__",
        "__SUPPORTED_TYPES__",
        "__SLOT_BOUND_CHECK__",
        "__FACE_INDICES__",
        "__NODE_TYPE__",
        "__NODE_NAME__",
        "__MAX_NODES__",
        "__FROM_NODE__",
        "__FROM_SOCKET__",
        "__TO_NODE__",
        "__TO_SOCKET__",
        "__BASE_COLOR__",
        "__METALLIC__",
        "__ROUGHNESS__",
        "__IOR__",
        "__TRANSMISSION__",
        "__EMISSION_COLOR__",
        "__EMISSION_STRENGTH__",
        "__LIGHT_NAME__",
        "__TARGET_NAME__",
        "__ROLE__",
        "__LINK_STATE__",
    ):
        assert token not in code, f"Unreplaced placeholder {token} in generated Blender code"


# ─── FR-Shading-001: Material Management ────────────────────────────────────


@pytest.mark.asyncio
async def test_fr_shading_001_material_management_create_duplicate_delete_list() -> None:
    gateway = FakeGateway(
        {
            "executed": True,
            "result": json.dumps(
                {
                    "target_name": "Bronze",
                    "material_name": "Bronze",
                    "operation": "create_material",
                    "changed": True,
                    "details": {"use_nodes": True},
                    "message": "Material ready",
                }
            ),
        }
    )
    orchestrator = create_shading_feature(gateway)
    assert isinstance(orchestrator, IShadingAggregate)

    created = await orchestrator.execute(
        MaterialManagementRequestVO(operation="create_material", material_name="Bronze")
    )
    assert created.material_name == "Bronze"
    assert created.changed is True
    assert '"Bronze"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {
        "target_name": "Bronze_Copy",
        "material_name": "Bronze_Copy",
        "operation": "duplicate_material",
        "changed": True,
        "details": {"source_name": "Bronze"},
    }
    duplicated = await orchestrator.execute(
        MaterialManagementRequestVO(
            operation="duplicate_material",
            source_name="Bronze",
            material_name="Bronze_Copy",
        )
    )
    assert duplicated.material_name == "Bronze_Copy"
    assert '"Bronze"' in gateway.codes[-1]
    assert '"Bronze_Copy"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {
        "materials": [{"name": "Bronze", "use_nodes": True, "users": 1}],
        "count": 1,
        "message": "Materials listed",
    }
    listed = await orchestrator.execute(MaterialManagementRequestVO(operation="list_materials", limit=10))
    assert listed.count == 1
    assert listed.materials[0]["name"] == "Bronze"
    assert "[:10]" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {"target_name": "Bronze_Copy", "material_name": "Bronze_Copy", "changed": True}
    deleted = await orchestrator.execute(
        MaterialManagementRequestVO(operation="delete_material", material_name="Bronze_Copy")
    )
    assert deleted.changed is True
    assert '"Bronze_Copy"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])


@pytest.mark.asyncio
async def test_fr_shading_001_material_idempotency_and_missing_targets() -> None:
    gateway = FakeGateway({"target_name": "Existing", "material_name": "Existing", "changed": False})
    orchestrator = create_shading_feature(gateway)

    existing = await orchestrator.create_material("Existing")
    assert existing.changed is False

    class FailingGateway:
        async def execute_blender_code(self, code: str) -> object:
            _ = code
            return {"executed": False, "error": "Material not found"}

    failing_orchestrator = create_shading_feature(FailingGateway())
    with pytest.raises(RuntimeError, match="Material not found"):
        await failing_orchestrator.duplicate_material("MissingSrc", "Dst")
    with pytest.raises(RuntimeError, match="Material not found"):
        await failing_orchestrator.delete_material("MissingMat")


# ─── FR-Shading-002: Material Slots & Face Assignment ───────────────────────


@pytest.mark.asyncio
async def test_fr_shading_002_material_slot_and_face_assignment_operations() -> None:
    gateway = FakeGateway({"target_name": "Cube", "material_name": "MatA", "slot_index": 0, "changed": True})
    orchestrator = create_shading_feature(gateway)

    assigned = await orchestrator.execute(
        MaterialSlotRequestVO(operation="set_material", object_name="Cube", material_name="MatA", slot_index=0)
    )
    assert assigned.target_name == "Cube"
    assert assigned.slot_index == 0
    assert '"Cube"' in gateway.codes[-1]
    assert '"MatA"' in gateway.codes[-1]
    assert "slot_idx = 0" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {"target_name": "Cube", "material_name": "MatB", "slot_index": 1, "changed": True}
    slot_added = await orchestrator.execute(
        MaterialSlotRequestVO(operation="add_material_slot", object_name="Cube", material_name="MatB")
    )
    assert slot_added.slot_index == 1
    assert f"len(obj.material_slots) >= {MAX_SLOT_INDEX + 1}" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {"target_name": "Cube", "material_name": None, "slot_index": 2, "changed": True}
    empty_slot = await orchestrator.add_material_slot("Cube", material_name=None)
    assert empty_slot.material_name is None
    assert empty_slot.slot_index == 2
    assert "mat_name = None" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {
        "target_name": "Cube",
        "material_name": "MatB",
        "slot_index": 1,
        "changed": True,
        "details": {"assigned_faces": 2},
    }
    faces = await orchestrator.execute(
        MaterialSlotRequestVO(
            operation="assign_material_to_faces",
            object_name="Cube",
            material_name="MatB",
            face_indices=(0, 2),
        )
    )
    assert faces.details["assigned_faces"] == 2
    assert "[0, 2]" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])


@pytest.mark.asyncio
async def test_fr_shading_002_slot_and_face_validation_bounds() -> None:
    gateway = FakeGateway({})
    orchestrator = create_shading_feature(gateway)

    with pytest.raises(ValueError, match="face_indices must not be empty"):
        await orchestrator.assign_material_to_faces("Cube", "MatA", ())
    with pytest.raises(ValueError, match="non-negative"):
        await orchestrator.assign_material_to_faces("Cube", "MatA", (-1, 0))
    with pytest.raises(ValueError, match="slot_index"):
        await orchestrator.set_material("Cube", "MatA", slot_index=-1)
    with pytest.raises(ValueError, match="slot_index"):
        await orchestrator.set_material("Cube", "MatA", slot_index=MAX_SLOT_INDEX + 1)
    with pytest.raises(ValueError, match="slot_index"):
        await orchestrator.assign_material_to_faces("Cube", "MatA", (0,), slot_index=MAX_SLOT_INDEX + 1)
    with pytest.raises(ValueError, match="slot_index"):
        await orchestrator.assign_material_to_faces("Cube", "MatA", (0,), slot_index=-999)
    assert gateway.codes == []


# ─── FR-Shading-003: Shader Node Graph ──────────────────────────────────────


@pytest.mark.asyncio
async def test_fr_shading_003_shader_graph_operations_and_allowlist() -> None:
    gateway = FakeGateway(
        {
            "material_name": "MatA",
            "nodes": [{"name": "Principled BSDF", "bl_idname": "ShaderNodeBsdfPrincipled", "label": ""}],
            "links": [],
            "node_count": 1,
        }
    )
    orchestrator = create_shading_feature(gateway)

    graph = await orchestrator.execute(ShaderGraphRequestVO(operation="get_shader_graph", material_name="MatA"))
    assert graph.node_count == 1
    assert '"MatA"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {"target_name": "Noise", "material_name": "MatA", "changed": True}
    added = await orchestrator.execute(
        ShaderGraphRequestVO(
            operation="add_shader_node",
            material_name="MatA",
            node_type="ShaderNodeTexNoise",
            node_name="Noise",
        )
    )
    assert added.target_name == "Noise"
    assert '"ShaderNodeTexNoise"' in gateway.codes[-1]
    assert f"len(tree.nodes) >= {MAX_SHADER_NODES}" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    # Allowed node type without custom node_name
    gateway.result = {"target_name": "ShaderNodeTexVoronoi", "material_name": "MatA", "changed": True}
    added_unnamed = await orchestrator.add_shader_node("MatA", "ShaderNodeTexVoronoi")
    assert added_unnamed.target_name == "ShaderNodeTexVoronoi"
    assert '"ShaderNodeTexVoronoi"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {"target_name": "MatA", "material_name": "MatA", "changed": True}
    linked = await orchestrator.execute(
        ShaderGraphRequestVO(
            operation="link_shader_nodes",
            material_name="MatA",
            from_node="Noise",
            from_socket="Color",
            to_node="Principled BSDF",
            to_socket="Base Color",
        )
    )
    assert linked.changed is True
    assert '"Noise"' in gateway.codes[-1]
    assert '"Principled BSDF"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    gateway.result = {"target_name": "Noise", "material_name": "MatA", "changed": True}
    removed = await orchestrator.execute(
        ShaderGraphRequestVO(operation="remove_shader_node", material_name="MatA", node_name="Noise")
    )
    assert removed.target_name == "Noise"
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    with pytest.raises(ValueError, match="Unsupported shader node type"):
        await orchestrator.add_shader_node("MatA", "ShaderNodeEvilInject")


@pytest.mark.asyncio
async def test_fr_shading_003_shader_graph_runtime_error_paths() -> None:
    class ErrorGateway:
        def __init__(self, msg: str) -> None:
            self.msg = msg

        async def execute_blender_code(self, code: str) -> object:
            _ = code
            return {"executed": False, "error": self.msg}

    orch_link_err = create_shading_feature(ErrorGateway("Source or target shader socket not found"))
    with pytest.raises(RuntimeError, match="socket not found"):
        await orch_link_err.link_shader_nodes("MatA", "A", "Out", "B", "MissingIn")

    orch_no_nodes = create_shading_feature(ErrorGateway("Material does not use shader nodes"))
    with pytest.raises(RuntimeError, match="does not use shader nodes"):
        await orch_no_nodes.remove_shader_node("MatA", "Noise")

    orch_node_limit = create_shading_feature(ErrorGateway(f"Shader node limit ({MAX_SHADER_NODES}) reached"))
    with pytest.raises(RuntimeError, match="Shader node limit"):
        await orch_node_limit.add_shader_node("MatA", "ShaderNodeTexNoise")


# ─── FR-Shading-004: Surface BSDF & Emission ────────────────────────────────


@pytest.mark.asyncio
async def test_fr_shading_004_surface_bsdf_and_emission_validation() -> None:
    gateway = FakeGateway({"target_name": "Gold", "material_name": "Gold", "changed": True})
    orchestrator = create_shading_feature(gateway)

    res = await orchestrator.execute(
        SurfaceBsdfRequestVO(
            operation="configure_principled_bsdf",
            material_name="Gold",
            base_color=(1.0, 0.8, 0.2, 1.0),
            metallic=1.0,
            roughness=0.25,
            ior=1.5,
            transmission_weight=0.0,
        )
    )
    assert res.material_name == "Gold"
    assert '"Gold"' in gateway.codes[-1]
    assert "ShaderNodeBsdfPrincipled" in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    emit = await orchestrator.execute(
        SurfaceBsdfRequestVO(
            operation="set_emission_shader",
            material_name="Gold",
            emission_color=(1.0, 0.5, 0.1, 1.0),
            emission_strength=5.0,
        )
    )
    assert emit.changed is True
    assert '"Gold"' in gateway.codes[-1]
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    # Boundary & invalid values
    with pytest.raises(ValueError, match="roughness"):
        await orchestrator.configure_principled_bsdf("Gold", roughness=1.5)
    with pytest.raises(ValueError, match="roughness"):
        await orchestrator.configure_principled_bsdf("Gold", roughness=math.nan)
    with pytest.raises(ValueError, match="metallic"):
        await orchestrator.configure_principled_bsdf("Gold", metallic=-0.1)
    with pytest.raises(ValueError, match="transmission_weight"):
        await orchestrator.configure_principled_bsdf("Gold", transmission_weight=1.1)
    with pytest.raises(ValueError, match="ior"):
        await orchestrator.configure_principled_bsdf("Gold", ior=0.5)
    with pytest.raises(ValueError, match="ior"):
        await orchestrator.configure_principled_bsdf("Gold", ior=3.5)
    with pytest.raises(ValueError, match="ior"):
        await orchestrator.configure_principled_bsdf("Gold", ior=math.nan)
    with pytest.raises(ValueError, match="base_color"):
        await orchestrator.configure_principled_bsdf("Gold", base_color=(0.5, 0.5))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="base_color"):
        await orchestrator.configure_principled_bsdf("Gold", base_color=(1.5, 0.0, 0.0, 1.0))
    with pytest.raises(ValueError, match="base_color"):
        await orchestrator.configure_principled_bsdf("Gold", base_color=(math.nan, 0.0, 0.0, 1.0))
    with pytest.raises(ValueError, match="emission_strength"):
        await orchestrator.set_emission_shader("Gold", emission_strength=-1.0)
    with pytest.raises(ValueError, match="emission_strength"):
        await orchestrator.set_emission_shader("Gold", emission_strength=EMISSION_STRENGTH_MAX + 1.0)
    with pytest.raises(ValueError, match="emission_strength"):
        await orchestrator.set_emission_shader("Gold", emission_strength=math.nan)
    with pytest.raises(ValueError, match="emission_color"):
        await orchestrator.set_emission_shader("Gold", emission_color=(0.1, 0.2, 0.3, 0.4, 0.5))  # type: ignore[arg-type]


# ─── FR-Shading-005: Light Linking ──────────────────────────────────────────


@pytest.mark.asyncio
async def test_fr_shading_005_light_linking_operations_and_validation() -> None:
    gateway = FakeGateway(
        {
            "target_name": "KeyLight",
            "changed": True,
            "details": {"target": "HeroMesh", "role": "RECEIVER", "link_state": "INCLUDE"},
        }
    )
    orchestrator = create_shading_feature(gateway)

    updated = await orchestrator.execute(
        LightLinkingRequestVO(
            operation="set_light_linking",
            light_name="KeyLight",
            target_name="HeroMesh",
            role="receiver",
            link_state="include",
        )
    )
    assert updated.target_name == "KeyLight"
    include_code = gateway.codes[-1]
    assert '"RECEIVER"' in include_code
    assert '"INCLUDE"' in include_code
    assert "target_obj not in col.objects" in include_code
    assert "target_col not in col.children" in include_code
    _assert_no_unreplaced_tokens(include_code)

    # EXCLUDE branch must generate unlink logic
    gateway.result = {
        "target_name": "KeyLight",
        "changed": True,
        "details": {"target": "HeroCollection", "role": "BLOCKER", "link_state": "EXCLUDE"},
    }
    excluded = await orchestrator.set_light_linking("KeyLight", "HeroCollection", role="blocker", link_state="exclude")
    assert excluded.target_name == "KeyLight"
    exclude_code = gateway.codes[-1]
    assert '"BLOCKER"' in exclude_code
    assert '"EXCLUDE"' in exclude_code
    assert "col.objects.unlink(target_obj)" in exclude_code
    assert "col.children.unlink(target_col)" in exclude_code
    _assert_no_unreplaced_tokens(exclude_code)

    gateway.result = {
        "target_name": "KeyLight",
        "changed": False,
        "details": {"receivers": ["HeroMesh"], "blockers": []},
    }
    inspected = await orchestrator.execute(LightLinkingRequestVO(operation="get_light_linking", light_name="KeyLight"))
    assert inspected.details["receivers"] == ["HeroMesh"]
    assert inspected.details["blockers"] == []
    _assert_no_unreplaced_tokens(gateway.codes[-1])

    with pytest.raises(ValueError, match="role"):
        await orchestrator.set_light_linking("KeyLight", "HeroMesh", role="INVALID")
    with pytest.raises(ValueError, match="link_state"):
        await orchestrator.set_light_linking("KeyLight", "HeroMesh", link_state="MAYBE")
    with pytest.raises(ValueError, match="target_name"):
        await orchestrator.set_light_linking("KeyLight", None)  # type: ignore[arg-type]


# ─── Utility & Orchestrator Dispatch Validation ─────────────────────────────


def test_fr_shading_001_utility_validation_and_gateway_parsing() -> None:
    # validate_material_name edge cases (Issue 9)
    with pytest.raises(ValueError, match="non-empty string"):
        validate_material_name(None)
    with pytest.raises(ValueError, match="must not be empty"):
        validate_material_name("   ")
    with pytest.raises(ValueError, match=str(MAX_MATERIAL_NAME_LENGTH)):
        validate_material_name("x" * (MAX_MATERIAL_NAME_LENGTH + 1))
    assert validate_material_name("  MatA  ") == "MatA"

    # validate_limit boundaries (Issue 8)
    with pytest.raises(ValueError, match="between 1"):
        validate_limit(0)
    with pytest.raises(ValueError, match=str(MAX_LIST_LIMIT)):
        validate_limit(MAX_LIST_LIMIT + 1)
    with pytest.raises(ValueError):
        validate_limit("abc")  # type: ignore[arg-type]
    assert validate_limit(100) == 100

    # validate_slot_index boundaries (Issue 10)
    assert validate_slot_index(0) == 0
    assert validate_slot_index(MAX_SLOT_INDEX) == MAX_SLOT_INDEX
    with pytest.raises(ValueError):
        validate_slot_index(-1)
    with pytest.raises(ValueError):
        validate_slot_index(MAX_SLOT_INDEX + 1)

    # validate_rgba (Issue 4)
    assert validate_rgba((0.1, 0.2, 0.3)) == (0.1, 0.2, 0.3, 1.0)
    with pytest.raises(ValueError, match="3 or 4"):
        validate_rgba((0.1, 0.2))
    with pytest.raises(ValueError, match="3 or 4"):
        validate_rgba((0.1, 0.2, 0.3, 0.4, 0.5))

    # parse_gateway_mapping branches (Issue 7)
    with pytest.raises(RuntimeError, match="boom"):
        parse_gateway_mapping({"executed": False, "error": "boom"})
    with pytest.raises(RuntimeError, match="non-object"):
        parse_gateway_mapping({"executed": True, "result": 123})
    assert parse_gateway_mapping({"raw": 1}) == {"raw": 1}
    assert parse_gateway_mapping(SimpleNamespace(data={"ok": True})) == {"ok": True}
    assert parse_gateway_mapping(SimpleNamespace(data='{"ok": 2}')) == {"ok": 2}
    with pytest.raises(RuntimeError, match="non-object"):
        parse_gateway_mapping("not-a-mapping")

    # extract_* helpers
    assert extract_details({"details": {"a": 1}}) == {"a": 1}
    assert extract_details({}) == {}
    assert extract_records({"nodes": [{"n": 1}, "bad"]}, "nodes") == ({"n": 1},)
    assert extract_int({"slot": "3"}, "slot") == 3
    assert extract_int({"slot": True}, "slot", default=5) == 5
    assert extract_str({"mat": None}, "mat") is None
    assert extract_str({"mat": "Gold"}, "mat") == "Gold"


@pytest.mark.asyncio
async def test_fr_shading_003_orchestrator_dispatch_required_fields() -> None:
    orchestrator = create_shading_feature(FakeGateway({}))

    with pytest.raises(ValueError, match="Unknown shading operation request"):
        await orchestrator.execute("invalid")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="Unsupported material management operation"):
        await orchestrator.execute(MaterialManagementRequestVO(operation="nope", material_name="M"))
    with pytest.raises(ValueError, match="source_name is required"):
        await orchestrator.execute(MaterialManagementRequestVO(operation="duplicate_material", material_name="M"))
    with pytest.raises(ValueError, match="Unsupported material slot operation"):
        await orchestrator.execute(MaterialSlotRequestVO(operation="nope", object_name="Cube"))
    with pytest.raises(ValueError, match="Unsupported shader graph operation"):
        await orchestrator.execute(ShaderGraphRequestVO(operation="nope", material_name="M"))
    with pytest.raises(ValueError, match="node_type is required"):
        await orchestrator.execute(ShaderGraphRequestVO(operation="add_shader_node", material_name="M"))
    with pytest.raises(ValueError, match="from_node"):
        await orchestrator.execute(
            ShaderGraphRequestVO(operation="link_shader_nodes", material_name="M", from_node="A")
        )
    with pytest.raises(ValueError, match="node_name is required"):
        await orchestrator.execute(ShaderGraphRequestVO(operation="remove_shader_node", material_name="M"))
    with pytest.raises(ValueError, match="Unsupported surface BSDF operation"):
        await orchestrator.execute(SurfaceBsdfRequestVO(operation="nope", material_name="M"))
    with pytest.raises(ValueError, match="Unsupported light linking operation"):
        await orchestrator.execute(LightLinkingRequestVO(operation="nope", light_name="L"))
    with pytest.raises(ValueError, match="target_name is required"):
        await orchestrator.execute(LightLinkingRequestVO(operation="set_light_linking", light_name="L"))


# ─── CLI Router, Gateway Adapter, Container Wiring & Legacy Keys ────────────


def test_fr_shading_002_cli_router_all_shading_action_families() -> None:
    gateway = FakeGateway({"target_name": "Cube", "material_name": "MatA", "slot_index": 0, "changed": True})
    shading = create_shading_feature(gateway)
    router = CliActionRouter(launcher=object(), shading=shading)

    gateway.result = {"materials": [{"name": "Default", "use_nodes": True, "users": 0}], "count": 1}
    routed_list = router.execute_action("list_materials", {"limit": 5})
    assert routed_list["count"] == 1

    gateway.result = {"target_name": "Cube", "material_name": "MatA", "slot_index": 1, "changed": True}
    routed_faces = router.execute_action(
        "assign_material_to_faces",
        {"object_name": "Cube", "material_name": "MatA", "face_indices": [0, 1], "slot_index": 1},
    )
    assert routed_faces["slot_index"] == 1

    gateway.result = {"material_name": "MatA", "nodes": [], "links": [], "node_count": 0}
    routed_graph = router.execute_action("get_shader_graph", {"material_name": "MatA"})
    assert routed_graph["material_name"] == "MatA"

    gateway.result = {"target_name": "Gold", "material_name": "Gold", "changed": True}
    routed_bsdf = router.execute_action(
        "configure_principled_bsdf",
        {"material_name": "Gold", "base_color": [1.0, 0.5, 0.0], "roughness": 0.2},
    )
    assert routed_bsdf["changed"] is True

    gateway.result = {"target_name": "KeyLight", "changed": True, "details": {"role": "BLOCKER"}}
    routed_link = router.execute_action(
        "set_light_linking",
        {"light_name": "KeyLight", "target_name": "Cube", "role": "BLOCKER", "link_state": "EXCLUDE"},
    )
    assert routed_link["target_name"] == "KeyLight"


@pytest.mark.asyncio
async def test_fr_shading_001_gateway_adapter_and_container_wiring() -> None:
    fake_client = MagicMock()
    fake_client.__enter__ = MagicMock(return_value=fake_client)
    fake_client.__exit__ = MagicMock(return_value=False)
    fake_client.send_command.return_value = {"status": "success", "result": {"ok": True}}

    with patch("modules.gateway.src.capabilities_socket_client.BlenderSocketClient", return_value=fake_client):
        adapter = BlenderCodeExecutorAdapter(lambda: 9876)
        res = await adapter.execute_blender_code("print(1)")
        assert res == {"ok": True}

        fake_client.send_command.return_value = {"status": "error", "message": "boom"}
        with pytest.raises(RuntimeError, match="boom"):
            await adapter.execute_blender_code("print(1)")

    mcp = create_mcp_feature()
    assert isinstance(mcp.shading, IShadingAggregate)

    assert "shading" in DISPATCHER_ACTION_SCHEMAS
    assert set(DISPATCHER_ACTION_SCHEMAS["shading"].keys()) == set(SHADING_ACTION_SCHEMAS.keys())
    assert len(SHADING_ACTION_SCHEMAS) == 13
    for legacy_key in ("set_material", "create_material", "set_material_properties", "set_material_texture"):
        assert legacy_key in DISPATCHER_ACTION_SCHEMAS["object"], f"Legacy key missing: {legacy_key}"
    assert hasattr(ISetMaterialProtocol, "set_material")


def test_fr_shading_001_shading_container_wire_idempotency_and_unwired_error() -> None:
    container = ShadingContainer(FakeGateway({}))
    with pytest.raises(RuntimeError, match="not wired"):
        _ = container.aggregate
    container.wire()
    first = container.aggregate
    container.wire()
    assert container.aggregate is first
