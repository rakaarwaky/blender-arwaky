from __future__ import annotations

import json

import pytest

from modules.rigging.src.capabilities_rigging_armature_executor import RiggingArmatureExecutor
from modules.rigging.src.capabilities_rigging_bone_collection_executor import RiggingBoneCollectionExecutor
from modules.rigging.src.capabilities_rigging_constraint_executor import RiggingConstraintExecutor
from modules.rigging.src.capabilities_rigging_deformation_executor import RiggingDeformationExecutor
from modules.rigging.src.capabilities_rigging_pose_executor import RiggingPoseExecutor
from modules.rigging.src.capabilities_rigging_shape_key_executor import RiggingShapeKeyExecutor
from modules.rigging.src.contract_rigging_aggregate import IRiggingAggregate
from modules.rigging.src.root_rigging_container import create_rigging_feature
from modules.rigging.src.taxonomy_rigging_vo import (
    RiggingArmatureRequestVO,
    RiggingBoneCollectionRequestVO,
    RiggingConstraintRequestVO,
    RiggingDeformationRequestVO,
    RiggingPoseRequestVO,
    RiggingShapeKeyRequestVO,
)


class FakeGateway:
    def __init__(self, result):
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str):
        self.codes.append(code)
        return self.result


def test_create_rigging_feature_returns_aggregate_contract() -> None:
    orchestrator = create_rigging_feature(FakeGateway({}))
    assert isinstance(orchestrator, IRiggingAggregate)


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

    assert result.bone_count == 2
    assert result.bones[1]["parent"] == "Root"


@pytest.mark.asyncio
async def test_create_armature_and_edit_bone_support_json_stdout_wrapper() -> None:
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
    assert "print(json.dumps(result))" in gateway.codes[0]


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
async def test_bone_collections_and_color_execute_and_validate() -> None:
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

    assigned = await orchestrator.assign_bone_to_collection(
        RiggingBoneCollectionRequestVO(
            armature_name="Rig",
            collection_name="Deform",
            bone_names=("Spine", "Head"),
            assign=True,
        )
    )
    assert assigned.changed is True

    with pytest.raises(ValueError, match="custom_color"):
        await RiggingBoneCollectionExecutor(FakeGateway({})).set_bone_color(
            RiggingBoneCollectionRequestVO(armature_name="Rig", bone_name="Spine", palette="CUSTOM")
        )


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

    reset_res = await orchestrator.reset_pose(RiggingPoseRequestVO(armature_name="Rig"))
    assert reset_res.changed is True

    lib_res = await orchestrator.apply_pose_library(
        RiggingPoseRequestVO(armature_name="Rig", pose_asset_name="Walk_Contact", blend_factor=0.5)
    )
    assert lib_res.changed is True

    with pytest.raises(ValueError, match="blend_factor"):
        await orchestrator.apply_pose_library(
            RiggingPoseRequestVO(armature_name="Rig", pose_asset_name="Walk_Contact", blend_factor=1.5)
        )


@pytest.mark.asyncio
async def test_constraint_supports_ik_and_rejects_unlisted_type_before_gateway() -> None:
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
    executor = RiggingConstraintExecutor(gateway)

    ik_res = await executor.configure_bone_constraint(
        RiggingConstraintRequestVO(
            armature_name="Rig",
            bone_name="Hand_L",
            constraint_type="IK",
            enabled=True,
            constraint_name="ArmIK",
            target_object="IK_Target",
            chain_count=2,
            pole_target="Pole_Target",
        )
    )
    assert ik_res.changed is True
    assert ik_res.constraint_name == "ArmIK"

    with pytest.raises(ValueError, match="Unsupported bone constraint type"):
        await executor.configure_bone_constraint(
            RiggingConstraintRequestVO(
                armature_name="Rig",
                bone_name="Bone",
                constraint_type="INVALID_CONSTRAINT",
                enabled=True,
            )
        )


@pytest.mark.asyncio
async def test_shape_key_rejects_value_outside_slider_limits() -> None:
    gateway = FakeGateway({})

    with pytest.raises(ValueError, match="within slider limits"):
        await RiggingShapeKeyExecutor(gateway).configure_shape_key(
            RiggingShapeKeyRequestVO(
                object_name="Mesh",
                shape_key_name="Smile",
                enabled=True,
                value=2.0,
                slider_min=0.0,
                slider_max=1.0,
            )
        )

    assert gateway.codes == []


@pytest.mark.asyncio
async def test_deformation_state_and_bind_armature_modifier() -> None:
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

    assert result.armature_modifiers[0]["object_name"] == "Rig"
    assert result.constraints[0]["type"] == "COPY_ROTATION"
    assert result.shape_keys[1]["name"] == "Smile"

    bind_gateway = FakeGateway(
        {
            "object_name": "Mesh",
            "changed": True,
            "operation": "bind_armature_modifier",
            "modifier_name": "Armature",
            "message": "Armature modifier bound",
        }
    )
    bound = await RiggingDeformationExecutor(bind_gateway).bind_armature_modifier(
        RiggingDeformationRequestVO(object_name="Mesh", armature_name="Rig", modifier_name="Armature", enabled=True)
    )
    assert bound.changed is True
    assert bound.modifier_name == "Armature"


def test_cli_action_router_routes_rigging_actions_to_orchestrator() -> None:
    from modules.cli.src.surface_cli_action_router import CliActionRouter

    gateway = FakeGateway(
        {
            "object_name": "HeroRig",
            "changed": True,
            "operation": "create_armature",
            "bone_name": "Root",
            "message": "Armature created",
        }
    )
    orchestrator = create_rigging_feature(gateway)
    router = CliActionRouter(launcher=object(), rigging=orchestrator)

    result = router.execute_action("create_armature", {"armature_name": "HeroRig", "bone_name": "Root"})
    assert result["changed"] is True
    assert result["object_name"] == "HeroRig"
    assert len(gateway.codes) == 1


def test_mcp_container_wires_rigging_orchestrator() -> None:
    from modules.mcp.src.root_mcp_container import create_mcp_feature

    container = create_mcp_feature()
    assert isinstance(container.rigging, IRiggingAggregate)
