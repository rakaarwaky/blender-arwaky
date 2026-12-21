from __future__ import annotations

import json

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.rigging.src.capabilities_rigging_armature_executor import RiggingArmatureExecutor
from modules.rigging.src.capabilities_rigging_bone_collection_executor import RiggingBoneCollectionExecutor
from modules.rigging.src.capabilities_rigging_constraint_executor import RiggingConstraintExecutor
from modules.rigging.src.capabilities_rigging_pose_executor import RiggingPoseExecutor
from modules.rigging.src.contract_rigging_aggregate import IRiggingAggregate
from modules.rigging.src.root_rigging_container import RiggingContainer, create_rigging_feature
from modules.rigging.src.taxonomy_rigging_event import RIGGING_SHAPE_KEY_CONFIGURED, RiggingDomainEvent
from modules.rigging.src.taxonomy_rigging_vo import (
    RiggingArmatureRequestVO,
    RiggingBoneCollectionRequestVO,
    RiggingConstraintRequestVO,
    RiggingDeformationRequestVO,
    RiggingPoseRequestVO,
    RiggingShapeKeyRequestVO,
)
from modules.rigging.src.utility_rigging_code_builder import (
    build_assign_bone_to_collection_code,
    build_bind_armature_modifier_code,
    build_configure_bone_constraint_code,
    build_configure_edit_bone_code,
    build_configure_shape_key_code,
    parse_rigging_gateway_result,
)


class FakeGateway:
    def __init__(self, result: dict[str, object]) -> None:
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str) -> dict[str, object]:
        self.codes.append(code)
        return self.result


class FakeEventEmitter:
    def __init__(self) -> None:
        self.events: list[RiggingDomainEvent] = []

    async def emit(self, event: RiggingDomainEvent) -> None:
        self.events.append(event)


def test_create_rigging_feature_returns_aggregate_contract() -> None:
    container = RiggingContainer(FakeGateway({}))
    first = container.get_orchestrator()
    second = container.get_orchestrator()
    assert first is second
    assert isinstance(first, IRiggingAggregate)
    assert repr(first) == "RiggingOrchestrator()"

    orchestrator = create_rigging_feature(FakeGateway({}))
    assert isinstance(orchestrator, IRiggingAggregate)


def test_parse_rigging_gateway_result_raises_on_executed_false() -> None:
    with pytest.raises(RuntimeError, match="Explicit error"):
        parse_rigging_gateway_result({"executed": False, "error": "Explicit error"})

    with pytest.raises(RuntimeError, match="Gateway execution failed"):
        parse_rigging_gateway_result({"executed": False})


@pytest.mark.asyncio
async def test_inspect_armature_returns_typed_hierarchy() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Rig",
            "bone_count": 2,
            "bones": [{"name": "Root", "parent": None}, {"name": "Child", "parent": "Root"}],
        }
    )

    result = await create_rigging_feature(gateway).inspect_armature("Rig")

    assert result.object_name == "Rig"
    assert result.bone_count == 2
    assert result.bones[1]["parent"] == "Root"


@pytest.mark.asyncio
async def test_create_armature_supports_json_stdout_wrapper() -> None:
    gateway = FakeGateway(
        {
            "executed": True,
            "result": json.dumps(
                {
                    "object_name": "HeroRig",
                    "changed": True,
                    "operation": "create_armature",
                    "bone_name": "Root",
                    "message": "Armature created",
                }
            ),
        }
    )

    orchestrator = create_rigging_feature(gateway)
    created = await orchestrator.create_armature(
        RiggingArmatureRequestVO(armature_name="HeroRig", bone_name="Root", head=[0.0, 0.0, 0.0], tail=[0.0, 0.0, 1.0])
    )
    assert created.changed is True
    assert created.object_name == "HeroRig"
    assert created.operation == "create_armature"
    assert created.bone_name == "Root"
    assert created.message == "Armature created"
    assert len(gateway.codes) == 1


@pytest.mark.asyncio
async def test_configure_edit_bone_rejects_zero_length_and_self_parent_before_gateway() -> None:
    gateway = FakeGateway({})
    executor = RiggingArmatureExecutor(gateway)

    with pytest.raises(ValueError, match="Zero-length bone"):
        await executor.configure_edit_bone(
            RiggingArmatureRequestVO(
                armature_name="Rig",
                operation="add",
                bone_name="Spine",
                head=[1.0, 2.0, 3.0],
                tail=[1.0, 2.0, 3.0],
            )
        )
    assert gateway.codes == []

    with pytest.raises(ValueError, match="hierarchy cycle"):
        await executor.configure_edit_bone(
            RiggingArmatureRequestVO(
                armature_name="Rig",
                operation="parent",
                bone_name="Spine",
                parent_name="Spine",
            )
        )
    assert gateway.codes == []


@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["rename", "extrude", "subdivide", "symmetrize"])
async def test_configure_edit_bone_delegates_operations(operation: str) -> None:
    gateway = FakeGateway(
        {
            "object_name": "Rig",
            "changed": True,
            "operation": f"configure_edit_bone:{operation}",
            "bone_name": "Spine_Renamed" if operation == "rename" else "Spine",
            "message": f"EditBone {operation} completed",
        }
    )
    orchestrator = create_rigging_feature(gateway)
    res = await orchestrator.configure_edit_bone(
        RiggingArmatureRequestVO(
            armature_name="Rig",
            operation=operation,
            bone_name="Spine",
            new_bone_name="Spine_Renamed" if operation == "rename" else None,
            subdivide_cuts=2,
        )
    )
    assert res.changed is True
    assert res.operation == f"configure_edit_bone:{operation}"
    assert len(gateway.codes) == 1
    assert str(
        build_configure_edit_bone_code(
            RiggingArmatureRequestVO(armature_name="Rig", operation=operation, bone_name="Spine")
        )
    )


@pytest.mark.asyncio
async def test_bone_collections_execute_create_and_assign() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Rig",
            "changed": True,
            "operation": "configure_bone_collection:create",
            "collection_name": "Deform",
            "message": "BoneCollection create completed",
        }
    )
    orchestrator = create_rigging_feature(gateway)

    col = await orchestrator.configure_bone_collection(
        RiggingBoneCollectionRequestVO(armature_name="Rig", collection_name="Deform", operation="create")
    )
    assert col.changed is True
    assert col.collection_name == "Deform"
    assert len(gateway.codes) == 1

    assigned = await orchestrator.assign_bone_to_collection(
        RiggingBoneCollectionRequestVO(
            armature_name="Rig",
            collection_name="Deform",
            bone_names=("Spine", "Head"),
            assign=True,
        )
    )
    assert assigned.changed is True
    assert len(gateway.codes) == 2


def test_assign_bone_to_collection_deduplicates_bone_name() -> None:
    code = str(
        build_assign_bone_to_collection_code(
            RiggingBoneCollectionRequestVO(
                armature_name="Rig",
                collection_name="Deform",
                bone_name="Spine",
                bone_names=("Spine", "Head"),
            )
        )
    )
    assert '["Spine", "Head"]' in code


@pytest.mark.asyncio
async def test_set_bone_color_executes_and_validates() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Rig",
            "changed": True,
            "operation": "set_bone_color",
            "bone_name": "Spine",
            "message": "Bone color updated",
        }
    )
    orchestrator = create_rigging_feature(gateway)
    colored = await orchestrator.set_bone_color(
        RiggingBoneCollectionRequestVO(
            armature_name="Rig",
            bone_name="Spine",
            palette="CUSTOM",
            custom_color=[0.1, 0.5, 0.9],
        )
    )
    assert colored.changed is True
    assert colored.bone_name == "Spine"
    assert len(gateway.codes) == 1

    color_gateway = FakeGateway({})
    with pytest.raises(ValueError, match="custom_color"):
        await RiggingBoneCollectionExecutor(color_gateway).set_bone_color(
            RiggingBoneCollectionRequestVO(armature_name="Rig", bone_name="Spine", palette="CUSTOM")
        )
    assert color_gateway.codes == []


@pytest.mark.asyncio
async def test_pose_transform_requires_three_finite_values() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="exactly 3 numbers"):
        await RiggingPoseExecutor(gateway).set_pose_bone_transform(
            RiggingPoseRequestVO(armature_name="Rig", bone_name="Bone", location=[0.0, 0.0])
        )
    assert gateway.codes == []


@pytest.mark.asyncio
async def test_pose_transform_requires_at_least_one_vector() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="at least one pose transform"):
        await RiggingPoseExecutor(gateway).set_pose_bone_transform(
            RiggingPoseRequestVO(armature_name="Rig", bone_name="Bone")
        )
    assert gateway.codes == []


@pytest.mark.asyncio
async def test_pose_quaternion_reset_and_pose_library() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Rig",
            "changed": True,
            "operation": "set_pose_bone_transform",
            "bone_name": "Arm_L",
            "message": "Pose bone transform updated",
        }
    )
    orchestrator = create_rigging_feature(gateway)

    res = await orchestrator.set_pose_bone_transform(
        RiggingPoseRequestVO(
            armature_name="Rig",
            bone_name="Arm_L",
            rotation_quaternion=[1.0, 0.0, 0.0, 0.0],
            rotation_mode="QUATERNION",
        )
    )
    assert res.changed is True
    assert res.bone_name == "Arm_L"

    reset_res = await orchestrator.reset_pose(RiggingPoseRequestVO(armature_name="Rig"))
    assert reset_res.changed is True

    lib_res = await orchestrator.apply_pose_library(
        RiggingPoseRequestVO(armature_name="Rig", pose_asset_name="Walk_Contact", blend_factor=0.5)
    )
    assert lib_res.changed is True
    assert len(gateway.codes) == 3

    with pytest.raises(ValueError, match="blend_factor"):
        await orchestrator.apply_pose_library(
            RiggingPoseRequestVO(armature_name="Rig", pose_asset_name="Walk_Contact", blend_factor=1.5)
        )
    assert len(gateway.codes) == 3


@pytest.mark.asyncio
@pytest.mark.parametrize("chain_count", [0, 2])
async def test_constraint_supports_ik_and_rejects_unlisted_type_before_gateway(chain_count: int) -> None:
    gateway = FakeGateway(
        {
            "object_name": "Rig",
            "changed": True,
            "operation": "configure_bone_constraint",
            "bone_name": "Hand_L",
            "constraint_name": "ArmIK",
            "message": "Bone constraint configured",
        }
    )
    orchestrator = create_rigging_feature(gateway)

    ik_res = await orchestrator.configure_bone_constraint(
        RiggingConstraintRequestVO(
            armature_name="Rig",
            bone_name="Hand_L",
            constraint_type="IK",
            enabled=True,
            constraint_name="ArmIK",
            target_object="IK_Target",
            chain_count=chain_count,
            pole_target="Pole_Target",
            pole_subtarget="PoleBone",
        )
    )
    assert ik_res.changed is True
    assert ik_res.constraint_name == "ArmIK"
    assert len(gateway.codes) == 1

    bad_gateway = FakeGateway({})
    with pytest.raises(ValueError, match="Unsupported bone constraint type"):
        await RiggingConstraintExecutor(bad_gateway).configure_bone_constraint(
            RiggingConstraintRequestVO(
                armature_name="Rig",
                bone_name="Bone",
                constraint_type="INVALID_CONSTRAINT",
                enabled=True,
            )
        )
    assert bad_gateway.codes == []


def test_constraint_builder_validates_chain_count_bounds() -> None:
    with pytest.raises(ValueError, match="chain_count"):
        build_configure_bone_constraint_code(
            RiggingConstraintRequestVO(
                armature_name="Rig",
                bone_name="Hand_L",
                constraint_type="IK",
                chain_count=999,
            )
        )


@pytest.mark.asyncio
async def test_shape_key_rejects_value_outside_slider_limits() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="within slider limits"):
        RiggingShapeKeyRequestVO(
            object_name="Mesh",
            shape_key_name="Smile",
            enabled=True,
            value=2.0,
            slider_min=0.0,
            slider_max=1.0,
        )

    with pytest.raises(ValueError, match="slider_min"):
        RiggingShapeKeyRequestVO(
            object_name="Mesh",
            shape_key_name="Smile",
            enabled=True,
            value=0.5,
            slider_min=1.0,
            slider_max=0.0,
        )
    assert gateway.codes == []


@pytest.mark.asyncio
@pytest.mark.parametrize("enabled", [True, False])
async def test_shape_key_configure_emits_event(enabled: bool) -> None:
    gateway = FakeGateway(
        {
            "object_name": "Mesh",
            "changed": True,
            "operation": "configure_shape_key",
            "shape_key_name": "Smile",
            "message": "Shape key configured" if enabled else "Shape key removed",
        }
    )
    emitter = FakeEventEmitter()
    orchestrator = create_rigging_feature(gateway, event_emitter=emitter)

    res = await orchestrator.configure_shape_key(
        RiggingShapeKeyRequestVO(
            object_name="Mesh",
            shape_key_name="Smile",
            enabled=enabled,
            value=0.5,
            slider_min=0.0,
            slider_max=1.0,
        )
    )
    assert res.changed is True
    assert res.shape_key_name == "Smile"
    assert len(gateway.codes) == 1
    assert len(emitter.events) == 1
    assert emitter.events[0].event_name == RIGGING_SHAPE_KEY_CONFIGURED


def test_shape_key_builder_boundary_values() -> None:
    code = str(
        build_configure_shape_key_code(
            RiggingShapeKeyRequestVO(
                object_name="Mesh",
                shape_key_name="Smile",
                enabled=True,
                value=1.0,
                slider_min=0.0,
                slider_max=1.0,
            )
        )
    )
    assert "Smile" in code


@pytest.mark.asyncio
async def test_get_deformation_state_returns_typed_snapshot() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Mesh",
            "armature_modifiers": [{"name": "Armature", "object_name": "Rig"}],
            "constraints": [{"name": "CopyRotation", "type": "COPY_ROTATION"}],
            "shape_keys": [{"name": "Basis", "value": 0.0}, {"name": "Smile", "value": 0.5}],
        }
    )

    orchestrator = create_rigging_feature(gateway)
    result = await orchestrator.get_deformation_state("Mesh")

    assert result.object_name == "Mesh"
    assert result.armature_modifiers[0]["object_name"] == "Rig"
    assert result.constraints[0]["type"] == "COPY_ROTATION"
    assert result.shape_keys[1]["name"] == "Smile"


@pytest.mark.asyncio
@pytest.mark.parametrize("enabled", [True, False])
async def test_bind_armature_modifier_executes_via_orchestrator(enabled: bool) -> None:
    gateway = FakeGateway(
        {
            "object_name": "Mesh",
            "changed": True,
            "operation": "bind_armature_modifier",
            "modifier_name": "Armature",
            "message": "Armature modifier bound" if enabled else "Armature modifier unbound",
        }
    )
    orchestrator = create_rigging_feature(gateway)
    bound = await orchestrator.bind_armature_modifier(
        RiggingDeformationRequestVO(
            object_name="Mesh",
            armature_name="Rig" if enabled else None,
            modifier_name="Armature",
            enabled=enabled,
        )
    )
    assert bound.changed is True
    assert bound.modifier_name == "Armature"
    assert len(gateway.codes) == 1
    assert str(
        build_bind_armature_modifier_code(
            RiggingDeformationRequestVO(
                object_name="Mesh",
                armature_name="Rig" if enabled else None,
                enabled=enabled,
            )
        )
    )


@pytest.mark.parametrize(
    ("action_name", "params", "gateway_result"),
    [
        (
            "inspect_armature",
            {"object_name": "HeroRig", "limit": 10},
            {"object_name": "HeroRig", "bone_count": 1, "bones": [{"name": "Root", "parent": None}]},
        ),
        (
            "create_armature",
            {"armature_name": "HeroRig", "bone_name": "Root", "head": [0, 0, 0], "tail": [0, 0, 1]},
            {"object_name": "HeroRig", "changed": True, "operation": "create_armature", "bone_name": "Root"},
        ),
        (
            "configure_edit_bone",
            {"armature_name": "HeroRig", "bone_name": "Spine", "operation": "add"},
            {"object_name": "HeroRig", "changed": True, "operation": "configure_edit_bone:add", "bone_name": "Spine"},
        ),
        (
            "configure_bone_collection",
            {"armature_name": "HeroRig", "collection_name": "Deform", "operation": "create"},
            {
                "object_name": "HeroRig",
                "changed": True,
                "operation": "configure_bone_collection:create",
                "collection_name": "Deform",
            },
        ),
        (
            "assign_bone_to_collection",
            {"armature_name": "HeroRig", "collection_name": "Deform", "bone_name": "Spine"},
            {
                "object_name": "HeroRig",
                "changed": True,
                "operation": "assign_bone_to_collection",
                "collection_name": "Deform",
                "bone_name": "Spine",
            },
        ),
        (
            "set_bone_color",
            {"armature_name": "HeroRig", "bone_name": "Spine", "palette": "CUSTOM", "custom_color": [0.2, 0.4, 0.6]},
            {"object_name": "HeroRig", "changed": True, "operation": "set_bone_color", "bone_name": "Spine"},
        ),
        (
            "set_pose_bone_transform",
            {"armature_name": "HeroRig", "bone_name": "Spine", "location": [0.1, 0.2, 0.3]},
            {"object_name": "HeroRig", "changed": True, "operation": "set_pose_bone_transform", "bone_name": "Spine"},
        ),
        (
            "reset_pose",
            {"armature_name": "HeroRig"},
            {"object_name": "HeroRig", "changed": True, "operation": "reset_pose"},
        ),
        (
            "apply_pose_library",
            {"armature_name": "HeroRig", "pose_asset_name": "Walk_Contact", "blend_factor": 0.5},
            {"object_name": "HeroRig", "changed": True, "operation": "apply_pose_library"},
        ),
        (
            "configure_bone_constraint",
            {"armature_name": "HeroRig", "bone_name": "Hand_L", "constraint_type": "IK", "enabled": False},
            {"object_name": "HeroRig", "changed": True, "operation": "configure_bone_constraint"},
        ),
        (
            "configure_shape_key",
            {"object_name": "Mesh", "shape_key_name": "Smile", "enabled": True, "value": 0.5},
            {"object_name": "Mesh", "changed": True, "operation": "configure_shape_key", "shape_key_name": "Smile"},
        ),
        (
            "get_deformation_state",
            {"object_name": "Mesh"},
            {"object_name": "Mesh", "armature_modifiers": [], "constraints": [], "shape_keys": []},
        ),
        (
            "bind_armature_modifier",
            {"object_name": "Mesh", "armature_name": "HeroRig", "enabled": True},
            {
                "object_name": "Mesh",
                "changed": True,
                "operation": "bind_armature_modifier",
                "modifier_name": "Armature",
            },
        ),
    ],
)
def test_cli_action_router_routes_all_rigging_actions(
    action_name: str,
    params: dict[str, object],
    gateway_result: dict[str, object],
) -> None:
    gateway = FakeGateway(gateway_result)
    orchestrator = create_rigging_feature(gateway)
    router = CliActionRouter(launcher=object(), rigging=orchestrator)

    result = router.execute_action(action_name, params)
    assert result["object_name"] == gateway_result["object_name"]
    assert len(gateway.codes) == 1


def test_cli_action_router_rigging_requires_configured_orchestrator_and_armature_name() -> None:
    unconfigured = CliActionRouter(launcher=object())
    with pytest.raises(RuntimeError, match="Rigging orchestrator is not configured"):
        unconfigured.execute_action("inspect_armature", {"object_name": "Rig"})

    orchestrator = create_rigging_feature(FakeGateway({}))
    router = CliActionRouter(launcher=object(), rigging=orchestrator)
    with pytest.raises(ValueError, match="armature_name is required"):
        router.execute_action("bind_armature_modifier", {"object_name": "Mesh", "enabled": True})


@pytest.mark.asyncio
async def test_mcp_container_wires_and_routes_rigging_orchestrator() -> None:
    from modules.mcp.src.root_mcp_container import create_mcp_feature
    from modules.shared.src.taxonomy_core_vo import ToolName

    container = create_mcp_feature()
    assert isinstance(container.rigging, IRiggingAggregate)

    gateway = FakeGateway(
        {"object_name": "HeroRig", "changed": True, "operation": "reset_pose", "message": "Pose reset"}
    )
    container.routing._rigging = create_rigging_feature(gateway)
    res = await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "reset_pose", "args": {"armature_name": "HeroRig"}},
    )
    assert res["changed"] is True
    assert res["object_name"] == "HeroRig"
    assert len(gateway.codes) == 1
