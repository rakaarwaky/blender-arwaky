"""Unit and integration tests for modules/shading (FR-Shading-001..005)."""

from __future__ import annotations

import json

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.mcp.src.root_mcp_container import create_mcp_feature
from modules.object.src.contract_object_protocol import ISetMaterialProtocol
from modules.shading.src.contract_shading_aggregate import IShadingAggregate
from modules.shading.src.root_shading_container import ShadingContainer, create_shading_feature
from modules.shading.src.taxonomy_shading_vo import (
    LightLinkingRequestVO,
    MaterialManagementRequestVO,
    MaterialSlotRequestVO,
    ShaderGraphRequestVO,
    SurfaceBsdfRequestVO,
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


class FakeGateway:
    """In-memory fake gateway returning Mapping or JSON-wrapped executed payloads."""

    def __init__(self, result: object) -> None:
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str) -> object:
        self.codes.append(code)
        return self.result


@pytest.mark.asyncio
async def test_material_management_create_duplicate_delete_list() -> None:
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
    _require(isinstance(orchestrator, IShadingAggregate), "must implement IShadingAggregate")

    created = await orchestrator.execute(
        MaterialManagementRequestVO(operation="create_material", material_name="Bronze")
    )
    _require(created.material_name == "Bronze", "created material name mismatch")
    _require(created.changed is True, "created material should mark changed=True")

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
    _require(duplicated.material_name == "Bronze_Copy", "duplicated material name mismatch")

    gateway.result = {
        "materials": [{"name": "Bronze", "use_nodes": True, "users": 1}],
        "count": 1,
        "message": "Materials listed",
    }
    listed = await orchestrator.execute(MaterialManagementRequestVO(operation="list_materials", limit=10))
    _require(listed.count == 1, "expected 1 listed material")
    _require(listed.materials[0]["name"] == "Bronze", "expected Bronze in list")

    gateway.result = {"target_name": "Bronze_Copy", "material_name": "Bronze_Copy", "changed": True}
    deleted = await orchestrator.execute(
        MaterialManagementRequestVO(operation="delete_material", material_name="Bronze_Copy")
    )
    _require(deleted.changed is True, "delete should mark changed=True")


@pytest.mark.asyncio
async def test_material_slot_and_face_assignment_operations() -> None:
    gateway = FakeGateway({"target_name": "Cube", "material_name": "MatA", "slot_index": 0, "changed": True})
    orchestrator = create_shading_feature(gateway)

    assigned = await orchestrator.execute(
        MaterialSlotRequestVO(operation="set_material", object_name="Cube", material_name="MatA", slot_index=0)
    )
    _require(assigned.target_name == "Cube", "expected Cube target")
    _require(assigned.slot_index == 0, "expected slot_index=0")

    gateway.result = {"target_name": "Cube", "material_name": "MatB", "slot_index": 1, "changed": True}
    slot_added = await orchestrator.execute(
        MaterialSlotRequestVO(operation="add_material_slot", object_name="Cube", material_name="MatB")
    )
    _require(slot_added.slot_index == 1, "expected slot_index=1")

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
    _require(faces.details["assigned_faces"] == 2, "expected 2 assigned faces")


@pytest.mark.asyncio
async def test_material_slot_validation_rejects_bad_indices_before_gateway() -> None:
    gateway = FakeGateway({})
    orchestrator = create_shading_feature(gateway)

    with pytest.raises(ValueError, match="non-negative"):
        await orchestrator.assign_material_to_faces("Cube", "MatA", (-1, 0))
    with pytest.raises(ValueError, match="slot_index"):
        await orchestrator.set_material("Cube", "MatA", slot_index=-1)
    _require(gateway.codes == [], "validation should fail before gateway")


@pytest.mark.asyncio
async def test_shader_graph_operations_and_allowlist() -> None:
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
    _require(graph.node_count == 1, "expected 1 shader node")

    gateway.result = {"target_name": "Noise", "material_name": "MatA", "changed": True}
    added = await orchestrator.execute(
        ShaderGraphRequestVO(
            operation="add_shader_node",
            material_name="MatA",
            node_type="ShaderNodeTexNoise",
            node_name="Noise",
        )
    )
    _require(added.target_name == "Noise", "expected Noise node")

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
    _require(linked.changed is True, "expected link mutation")

    gateway.result = {"target_name": "Noise", "material_name": "MatA", "changed": True}
    removed = await orchestrator.execute(
        ShaderGraphRequestVO(operation="remove_shader_node", material_name="MatA", node_name="Noise")
    )
    _require(removed.target_name == "Noise", "expected Noise removed")

    with pytest.raises(ValueError, match="Unsupported shader node type"):
        await orchestrator.add_shader_node("MatA", "ShaderNodeEvilInject")


@pytest.mark.asyncio
async def test_surface_bsdf_and_emission_validation() -> None:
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
    _require(res.material_name == "Gold", "expected Gold material")

    emit = await orchestrator.execute(
        SurfaceBsdfRequestVO(
            operation="set_emission_shader",
            material_name="Gold",
            emission_color=(1.0, 0.5, 0.1, 1.0),
            emission_strength=5.0,
        )
    )
    _require(emit.changed is True, "expected emission mutation")

    with pytest.raises(ValueError, match="roughness"):
        await orchestrator.configure_principled_bsdf("Gold", roughness=1.5)
    with pytest.raises(ValueError, match="ior"):
        await orchestrator.configure_principled_bsdf("Gold", ior=0.5)
    with pytest.raises(ValueError, match="emission_strength"):
        await orchestrator.set_emission_shader("Gold", emission_strength=-1.0)


@pytest.mark.asyncio
async def test_light_linking_operations_and_validation() -> None:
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
            role="RECEIVER",
            link_state="INCLUDE",
        )
    )
    _require(updated.target_name == "KeyLight", "expected KeyLight")

    gateway.result = {
        "target_name": "KeyLight",
        "changed": False,
        "details": {"receivers": ["HeroMesh"], "blockers": []},
    }
    inspected = await orchestrator.execute(LightLinkingRequestVO(operation="get_light_linking", light_name="KeyLight"))
    _require(inspected.details["receivers"] == ["HeroMesh"], "expected HeroMesh receiver")

    with pytest.raises(ValueError, match="role"):
        await orchestrator.set_light_linking("KeyLight", "HeroMesh", role="INVALID")
    with pytest.raises(ValueError, match="link_state"):
        await orchestrator.set_light_linking("KeyLight", "HeroMesh", link_state="MAYBE")


def test_cli_action_router_and_mcp_container_wiring() -> None:
    gateway = FakeGateway({"materials": [{"name": "Default", "use_nodes": True, "users": 0}], "count": 1})
    shading = create_shading_feature(gateway)
    router = CliActionRouter(launcher=object(), shading=shading)

    routed = router.execute_action("list_materials", {"limit": 5})
    _require(routed["count"] == 1, "CLI router should route list_materials to ShadingOrchestrator")
    _require(len(gateway.codes) == 1, "expected 1 gateway execution")

    mcp = create_mcp_feature()
    _require(isinstance(mcp.shading, IShadingAggregate), "McpContainer.shading must implement IShadingAggregate")

    _require("shading" in DISPATCHER_ACTION_SCHEMAS, "shading domain missing from DISPATCHER_ACTION_SCHEMAS")
    _require("set_material" in DISPATCHER_ACTION_SCHEMAS["object"], "legacy object.set_material must remain")
    _require("create_material" in DISPATCHER_ACTION_SCHEMAS["object"], "legacy object.create_material must remain")
    _require(hasattr(ISetMaterialProtocol, "set_material"), "legacy ISetMaterialProtocol must remain intact")


def test_unwired_shading_container_raises() -> None:
    container = ShadingContainer(FakeGateway({}))
    with pytest.raises(RuntimeError, match="not wired"):
        _ = container.aggregate
